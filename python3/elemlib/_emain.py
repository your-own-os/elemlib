#!/usr/bin/env python3

# Copyright (c) 2005-2014 Fpemud <fpemud@sina.com>
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.


import os
import enum
import json
import sqlite3
import pathlib
import fnmatch
import functools
from datetime import datetime
from ._util import Util
from ._handy import DirType, Handy, DataError, InvalidCachedElement
from ._ebase import Element, ElementPartBase


class Library:

    class Type(enum.Enum):
        SYSTEM = enum.auto()
        USER = enum.auto()

    def __init__(self, library_type, read_only=False):
        assert isinstance(library_type, self.Type)

        self._libType = library_type
        self._bReadOnly = read_only

        # self._dataSrcDict
        self._dataSrcDict = {}
        if True:
            selfDir = os.path.dirname(os.path.realpath(__file__))
            for fn in os.listdir(os.path.join(selfDir, "edatasrc")):
                if fn == "__init__.py" or not fn.endswith(".py"):
                    continue
                modname = fn[:-3]    # remove ".py" extension
                exec("from .edatasrc.%s import DataSource" % (modname))
                self._dataSrcDict[modname] = eval("DataSource()")

        # self._dbConnDict
        self._dbConnDict = {}

    def dispose(self):
        del self._dbConnDict
        del self._dataSrcDict

    @property
    @functools.cache
    def all_etypes(self):
        selfDir = os.path.dirname(os.path.realpath(__file__))
        ret = []
        for fn in os.listdir(os.path.join(selfDir, "etype")):
            if fn == "__init__.py":
                continue
            if not fn.endswith(".py"):
                continue
            ret.append(fn[:-3].replace("_", "-"))
        return ret

    def is_sync_needed(self, etype):
        self._ensureDbConn(etype)

        for obj in self._dataSrcDict.values():
            if etype in obj.supported_etypes:
                if obj.retrieve_sync_data_last_update_time() > self.__readSyncDataLastUpdateTime(etype, obj.name):
                    return True
        return False

    def sync(self, etype):
        self._ensureDbConn(etype)

        for obj in self._dataSrcDict.values():
            if etype in obj.supported_etypes:
                dt = obj.retrieve_sync_data_last_update_time()
                if dt > self.__readSyncDataLastUpdateTime(etype, obj.name):
                    obj.retrieve_sync_data(etype, self._dbConnDict[etype])
                    self.__writeSyncDataLastUpdateTime(etype, obj.name, dt)

    def get_element(self, element_id, cache_constraint=None):
        etype, edatabase, eindex = Handy.splitElementId(element_id)
        self._ensureDbConn(etype)

        e = Element(self, etype, edatabase, eindex)
        for partId in self._iterateNeededParts(etype, edatabase, eindex, cache_constraint):
            if e.get_part(partId).get_cache_status() == ElementPartBase.CacheStatus.NOT_USABLE:
                return None
        return e

    def get_elements(self, element_wildcard, cache_constraint=None):
        etype, edatabase, eindex = Handy.splitElementId(element_wildcard)
        self._ensureDbConn(etype)

        ret = []
        for et in self.all_etypes:
            if not fnmatch.fnmatch(et, etype):
                continue
            for ed, ei in self._iterateSyncDataElementIds(et):
                if not fnmatch.fnmatch(ed, edatabase) or not fnmatch.fnmatch(ei, eindex):
                    continue
                if not self._iterateNeededParts(et, ed, ei, cache_constraint):
                    continue
                e = Element(self, et, ed, ei)
                for partId in self._iterateNeededParts(etype, edatabase, eindex, cache_constraint):
                    if e.get_part(partId).get_cache_status() == ElementPartBase.CacheStatus.NOT_USABLE:
                        e = None
                        break
                if e is not None:
                    ret.append(e)
        return ret

    def cache_element(self, element_id, cache_constraint):
        elem = self.get_element(element_id)
        if elem is None:
            raise ValueError("element \"%s\" not found" % (element_id))

        # FIXME
        for partId in self._iterateNeededParts(elem.etype, elem.edatabase, elem.eindex, cache_constraint):
            for obj in self._dataSrcDict.values():
                obj.retrieve_element_part(element_id, dstDir, cache_constraint)

    def remove_cached_element(self, element_id):
        assert False

    def clean(self):
        # clear old sync files in every etype in my directory
        for etype in self.all_etypes:
            for p in self._paths[:-1]:
                tConn = self._ensureDbConn(p, etype)
                if tConn is None:
                    continue
                try:
                    if etype not in self._dbConnDict:
                        mConn = self._ensureDbConn(self._paths[-1], etype, False)
                        if mConn is None:
                            continue
                        self._dbConnDict[etype] = mConn
                    if self.__readSyncDataLastUpdateTime(self._dbConnDict[etype]) <= self.__readSyncDataLastUpdateTime(tConn):
                        self._deleteDb(etype)
                finally:
                    tConn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.dispose()

    def _ensureDir(self, etype):
        if self._libType == self.Type.SYSTEM:
            dtype = DirType.SYSTEM
        elif self._libType == self.Type.USER:
            dtype = DirType.USER
        else:
            assert False

        pathList = []
        pathList.append(DirType.getDirPath(dtype))
        pathList.append(os.path.join(pathList[0], etype))

        for path in pathList:
            if not os.path.exists(path):
                os.makedirs(path)
                # FIXME: should ensure mode

    def _ensureDbConn(self, etype):
        if etype in self._dbConnDict:
            return

        # current directory
        self._ensureDir(etype)

        # current database
        conn = None
        cursor = None
        while True:
            if self._libType == self.Type.SYSTEM:
                dirType = DirType.SYSTEM
            elif self._libType == self.Type.USER:
                dirType = DirType.USER
            else:
                assert False

            fullfn = os.path.join(DirType.getDirPath(dirType), etype, ".sync-data")
            if os.path.exists(fullfn):
                conn = sqlite3.connect(fullfn)
                if Util.sqliteHasTables(conn, "datasrc", "element", "element_part"):
                    break
                else:
                    conn.close()
                    if self._bReadOnly:
                        raise DataError("invalid database file \"%s\"" % (fullfn))
                    Util.forceDelete(fullfn)

            conn = sqlite3.connect("file:%s%s" % (fullfn, "?mode=ro" if self._bReadOnly else ""), uri=True)
            cursor = conn.cursor()
            cursor.executescript('''
                CREATE TABLE datasrc (
                    name TEXT,
                    last_update_time TIMESTAMP NOT NULL,
                    PRIMARY KEY (name)
                );
                CREATE TABLE element (
                    edatabase TEXT NOT NULL,
                    eindex TEXT NOT NULL,
                    description TEXT,
                    from_datasrc TEXT NOT NULL,
                    PRIMARY KEY (edatabase, eindex, from_datasrc)
                );
                CREATE TABLE element_part (
                    edatabase TEXT NOT NULL,
                    eindex TEXT NOT NULL,
                    pname TEXT NOT NULL,
                    pversion TEXT NOT NULL,
                    is_exclusive BOOL NOT NULL,
                    is_void BOOL NOT NULL,
                    embed_parts TEXT NOT NULL DEFAULT "",
                    from_datasrc TEXT NOT NULL,
                    PRIMARY KEY (edatabase, eindex, pname, pversion, from_datasrc)
                );
            ''')
            break

        # parent database and union-view
        while True:
            s = " UNION ALL ".join(["SELECT '%s' AS datasrc, %d AS priority" % (obj.name, obj.priority) for obj in self._dataSrcDict.values()])

            if self._libType == self.Type.USER:
                fullfn = os.path.join(DirType.getDirPath(DirType.SYSTEM), etype, ".sync-data")
                if os.path.exists(fullfn):
                    cursor.execute("ATTACH DATABASE '%s' AS sys" % (fullfn))
                    cursor.executescript('''
                        WITH t_datasrc_priority (%s)
                        CREATE TEMP VIEW tmp.datasrc AS
                            SELECT sys.*, priority, 'sys' AS db FROM sys.datasrc, t_datasrc_priority WHERE sys.datasrc.name = t_datasrc_priority.datasrc
                            UNION ALL
                            SELECT sys.*, priority, 'main' AS db FROM main.datasrc, t_datasrc_priority WHERE sys.datasrc.name = t_datasrc_priority.datasrc;
                        CREATE TEMP VIEW tmp.element AS
                            SELECT *, 'sys' AS db FROM sys.element
                            UNION ALL
                            SELECT *, 'main' AS db FROM main.element;
                        CREATE TEMP VIEW tmp.element_part AS
                            SELECT *, 'sys' AS db FROM sys.element_part
                            UNION ALL
                            SELECT *, 'main' AS db FROM main.element_part;
                    ''' % (s))
                    break

            # all select should happen in tmp.*
            # FIXME: join priority
            cursor.executescript('''
                WITH t_datasrc_priority (%s)
                CREATE TEMP VIEW tmp.datasrc AS
                    SELECT sys.*, priority, 'sys' AS db FROM sys.datasrc, t_datasrc_priority WHERE sys.datasrc.name = t_datasrc_priority.datasrc
                CREATE TEMP VIEW tmp.element AS
                    SELECT *, 'sys' AS db FROM sys.element;
                CREATE TEMP VIEW tmp.element_part AS
                    SELECT *, 'sys' AS db FROM sys.element_part;
            ''' % (s))
            break

        self._dbConnDict[etype] = conn

    def _iterateSyncDataElementIds(self, etype):
        c = self._dbConnDict[etype].cursor()
        c.execute(self.__getCteStr() + '''
            SELECT DISTINCT edatabase, eindex
                FROM (
                    SELECT edatabase, eindex, datasrc, db, last_update_time
                        FROM (
                            SELECT edatabase, eindex, sys.datasrc.name AS datasrc, sys.datasrc.last_update_time AS last_update_time, 'sys' AS db
                                FROM sys.element, sys.datasrc
                                WHERE sys.element.from_datasrc = sys.datasrc.name
                            UNION ALL
                            SELECT edatabase, eindex, main.datasrc.name AS datasrc, main.datasrc.last_update_time AS last_update_time, 'main' AS db
                                FROM main.element, main.datasrc
                                WHERE main.element.from_datasrc = main.datasrc.name
                        )
                )
                WHERE (datasrc, db, last_update_time) IN tmp_datasrc_db_tm
        ''')
        row = c.fetchone()
        while row:
            yield (row['edatabase'], row['eindex'])
            row = c.fetchone()

    def _iterateNeededParts(self, etype, edatabase, eindex, cache_constraint):
        if cache_constraint is None:
            return True
        # FIXME
        return False

    def __readSyncDataLastUpdateTime(self, etype, datasrc):
        c = self._dbConnDict[etype].cursor()
        c.execute('''
            SELECT MAX(last_update_time)
                FROM (
                    SELECT last_update_time FROM sys.datasrc WHERE datasrc = ?
                    UNION ALL
                    SELECT last_update_time FROM main.datasrc WHERE datasrc = ?
                )
        ''', (datasrc, datasrc, ))
        rows = c.fetchall()
        if len(rows) > 0:
            assert len(rows) == 1
            return datetime.fromtimestamp(rows[0]['last_update_time'])
        else:
            return datetime.min

    def __writeSyncDataLastUpdateTime(self, etype, datasrc, value):
        c = self._dbConnDict[etype].cursor()
        c.execute('''
            UPSERT INTO main.datasrc (datasrc, last_update_time)
                VALUES (?, ?)
        ''', (datasrc, value.timestamp(), ))

    def __getCteStr(self):
        ret = '''
            WITH tmp_datasrc_db_tm AS (
                SELECT datasrc, db, MAX(last_update_time) AS tm
                    FROM (
                        SELECT datasrc, db, last_update_time FROM sys.datasrc
                        UNION ALL
                        SELECT datasrc, db, last_update_time FROM main.datasrc
                    )
                    GROUP BY datasrc, db
            ),
        '''

        tlist = []
        for obj in self._dataSrcDict.values():
            tlist.append("SELECT '%s' AS datasrc, %d AS priority\n" % (obj.name, obj.priority))
        ret += "WITH tmp_datasrc_priority AS (\n"
        ret += "UNION ALL\n".join(tlist)
        ret += ")\n"

        return ret


class DefaultCachedElementBackend(CachedElementBackendBase):

    @classmethod
    def init_dir(cls, dir, upstream_element):
        info = {}

        if upstream_element.description != "":
            info["description"] = upstream_element.description

        info["parts"] = {}
        for p in upstream_element.get_parts():
            info["parts"][p.id] = {}
            if not p.is_exclusive_part():
                info["parts"][p.id]["exclusive"] = False
            if p.is_void_part():
                info["parts"][p.id]["void"] = True
            if len(p.get_embed_part_ids()) > 0:
                info["parts"][p.id]["embed-parts"] = p.get_embed_part_ids()

        cls._writeInfoFile(dir, info)

    def __init__(self, element, element_dir):
        super().__init__(element, element_dir)

        # load self._info
        self._info = {}
        try:
            with open(os.path.join(self._dir, ".info")) as f:
                self._info = json.load(f)
        except FileNotFoundError:
            raise InvalidCachedElement("no \".info\" file")

        # check self._info
        if len(self._info["parts"]) == 0:
            raise InvalidCachedElement("no part")

        # check self._info
        for i, v in enumerate(self._info["parts"].items()):
            partId, partData = v

            if not Handy.checkPartId(partId):
                raise InvalidCachedElement("invalid part-id")

            if partData.get("exclusive", True) and i > 0:
                raise InvalidCachedElement("exclusive part must be the first part")

            if partData.get("void", False) and len(partData.get("embed-parts", [])) > 0:
                raise InvalidCachedElement("void part can not have embed parts")

            for embedPartId in partData.get("embed-parts", []):
                if embedPartId not in self._info["parts"]:
                    raise InvalidCachedElement("invalid embed part")
                if self._info["parts"][embedPartId].get("exclusive", True):
                    raise InvalidCachedElement("can not embed an exclusive part")
                if len(self._info["parts"][embedPartId].get("embed-parts", [])) > 0:
                    raise InvalidCachedElement("can not embed an part that has embed parts")

    def get_description(self):
        return self._info.get("description", "")

    def get_parts(self):
        return [self.get_part(x) for x in self._info["parts"]]

    def has_part(self, part_id):
        return part_id in self._info["parts"]

    @functools.cache
    def get_part(self, part_id):
        assert self.has_part(part_id)
        return ElementPart(self._elem, part_id)

    def part_is_exclusive_part(self, part_id):
        return self._info["parts"][part_id].get("exclusive", True)

    def part_is_void_part(self, part_id):
        return self._info["parts"][part_id].get("void", False)

    def part_get_embed_part_ids(self, part_id):
        return self._info["parts"][part_id].get("embed-parts", [])

    def get_dir(self):
        return self._dir

    def part_get_dir(self, part_id):
        if self.part_is_exclusive_part(part_id):
            return self._dir
        else:
            return os.path.join(self._dir, "part-" + part_id)

    def part_is_update_needed(self, part_id):
        assert self.has_part(part_id)
        return False

    def part_remove(self, part_id):
        if self.part_is_exclusive_part(part_id):
            raise ValueError("can not removed exclusive part")

        for v in self._info["parts"].values():
            if part_id in v.get("embed-parts", []):
                raise ValueError("can not removed part that has been embedded")

        Util.forceDelete(self.part_get_dir(part_id))

        # remove part
        # remove embed void parts that are not used any more
        partData = self._info["parts"].pop(part_id)
        for pId in partData.get("embed-parts", []):
            if self.part_is_void_part(pId):
                bFound = False
                for v in self._info["parts"].values():
                    if pId in v.get("embed-parts", []):
                        bFound = True
                        break
                if not bFound:
                    del self._info["parts"][pId]
        self._writeInfoFile(self._dir, self._info)

    @staticmethod
    def _writeInfoFile(elementDir, elementInfo):
        fullfn = os.path.join(elementDir, ".info")
        pathlib.Path(fullfn).write_text(json.dumps(elementInfo, indent=4))  # FIXME: change to xz compressed file
