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
import glob
import json
import sqlite3
import pathlib
import fnmatch
import functools
from datetime import datetime
from ._util import Util
from ._handy import DirType, Handy, DataError, SyncError, InvalidCachedElement
from ._ebase import Element, ElementPart, CachedElementBackendBase
from ._edatasrc import ElementBackend


class Library:

    class Type(enum.Enum):
        SYSTEM = enum.auto()
        USER = enum.auto()

    def __init__(self, library_type, read_only=False):
        assert isinstance(library_type, self.Type)

        self._libType = library_type
        self._bReadOnly = read_only

        # self._dataSrcList
        self._dataSrcList = []
        if True:
            selfDir = os.path.dirname(os.path.realpath(__file__))
            for fn in os.listdir(os.path.join(selfDir, "edatasrc")):
                if fn == "__init__.py" or not fn.endswith(".py"):
                    continue
                modname = fn[:-3]    # remove ".py" extension
                exec("from .edatasrc.%s import DataSource" % (modname))
                self._dataSrcList.append(eval("DataSource()"))

        # self._dbConnDict
        self._dbConnDict = {}

    def dispose(self):
        del self._dbConnDict
        del self._paths
        del self._dataSrcList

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
        self._loadDb(etype)

        if self._syncDataLastUpdateTime[etype] is None:
            return True

        for ds in self._dataSrcList:
            if etype in ds.supported_etypes:
                if ds.retrieve_sync_data_last_update_time() > self._syncDataLastUpdateTime[etype]:
                    return True

        return False

    def sync(self, etype):
        if not self.is_sync_needed(etype):
            return

        self._syncDataLastUpdateTime[etype] = datetime.min
        self._syncData[etype] = {}

        for ds in self._dataSrcList:
            if etype not in ds.supported_etypes:
                continue

            self._syncDataLastUpdateTime[etype] = max(self._syncDataLastUpdateTime[etype], ds.get_last_update_time())

            for elementId, syncInfo in ds.retrieve_sync_data(etype):
                et, ed, ei = Handy.splitElementId(elementId)
                assert et == etype

                if (ed, ei) not in self._syncData[etype]:
                    self._syncData[etype][(ed, ei)] = syncInfo
                    for v in syncInfo["parts"].values():
                        v["data-source"] = ds.name
                    continue

                # check syncInfo compatiblility
                oldSyncInfo = self._syncData[etype][(ed, ei)]
                if syncInfo["backend-class"] != oldSyncInfo["backend-class"]:
                    raise SyncError("data source(s) contains incompatible information for element %s" % (elementId))
                for p in syncInfo["parts"]:
                    if p in oldSyncInfo["parts"]:
                        if syncInfo["parts"][p] != oldSyncInfo["parts"][p]:
                            raise SyncError("data source(s) contains incompatible information for element %s" % (elementId))
                    else:
                        # merge parts
                        oldSyncInfo["parts"][p] = syncInfo["parts"][p]
                        oldSyncInfo["parts"][p]["data-source"] = ds.name

        # save sync files
        self.__writeSyncDataFile(self._paths[-1], etype, self._syncData[etype])
        self.__writeSyncDataLastUpdateTimeFile(self._paths[-1], etype, self._syncDataLastUpdateTime[etype])

    def get_element(self, element_id):
        etype, edatabase, eindex = Handy.splitElementId(element_id)
        self._loadSyncData(etype)

        ret = Element(etype, edatabase, eindex)
        ret._attach_backend(ElementBackend(ret, self._syncData[etype][(edatabase, eindex)]))
        return ret

    def get_elements(self, element_wildcard):
        etype, edatabase, eindex = Handy.splitElementId(element_wildcard)
        self._loadSyncData(etype)

        ret = []
        for et in self.all_etypes:
            if not fnmatch.fnmatch(et, etype):
                continue
            for k, syncInfo in self._syncData[et].items():
                if not fnmatch.fnmatch(k[0], edatabase) or not fnmatch.fnmatch(k[1], eindex):
                    continue
                e = Element(et, k[0], k[1])
                e._attach_backend(ElementBackend(e, syncInfo))
                ret.append(e)
        return ret

    def get_cached_element(self, element_id):
        etype, edatabase, eindex = Handy.splitElementId(element_id)
        fulldn = os.path.join(self._paths[-1], etype, edatabase, eindex)
        if os.path.exists(fulldn):
            ret = Element(etype, edatabase, eindex)
            ret._attach_backend(DefaultCachedElementBackend(ret, fulldn))
            return ret
        else:
            return None

    def get_cached_elements(self, element_wildcard):
        ret = []
        for fulldn in glob.glob(os.path.join(self._paths[-1], element_wildcard)):
            element_id = fulldn.replace(self._paths[-1] + "/", "", 1)
            e = Element(*Handy.splitElementId(element_id))
            e._attach_backend(DefaultCachedElementBackend(e, fulldn))
            ret.append(e)
        return ret

    def cache_element(self, element_id, cacheOption):
        cloudElem = self.get_element(element_id)
        if cloudElem is None:
            raise ValueError("element \"%s\" not found" % (element_id))

        # FIXME
        try:
            localElem = Element(*Handy.splitElementId(element_id))



            localElem = self.get_cached_element(element_id)


        elementDir = os.path.join(self._paths[-1], element_id)


        os.makedirs(elementDir, exist_ok=True)


        # FIXME: get parts from every data source
        for ds in self._dataSrcList:
            ds.retrieve_element_part(element_id, dstDir, cacheOption)

    def remove_cached_element(self, element_id):
        # remove element directory
        fulldn = os.path.join(self._paths[-1], element_id)
        Util.forceDelete(fulldn)

        # remove edatabase directory if neccessary
        fulldn = os.path.dirname(fulldn)
        Util.removeEmptyDir(fulldn)

        # don't remove etype directory
        pass

    def clean(self):
        # clear old sync files in every etype in my directory
        for etype in self.all_etypes:
            for p in self._paths[:-1]:
                tConn = self.__ensureDbConn(p, etype)
                if tConn is None:
                    continue
                try:
                    if etype not in self._dbConnDict:
                        mConn = self.__ensureDbConn(self._paths[-1], etype, False)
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

            createTableSql = '''
                CREATE TABLE %s.last_update_time (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    datasrc TEXT NOT NULL,
                    last_update_time TIMESTAMP NOT NULL,
                );
                CREATE TABLE %s.elements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    edatabase TEXT NOT NULL,
                    eindex TEXT NOT NULL,
                    description TEXT,
                    from_datasrc TEXT NOT NULL
                );
                CREATE TABLE %s.element_parts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pname TEXT NOT NULL,
                    pversion TEXT NOT NULL,
                    is_exclusive BOOL NOT NULL,
                    is_void BOOL NOT NULL,
                    embed_parts TEXT NOT NULL,
                    element_id INTEGER NOT NULL,
                    from_datasrc TEXT NOT NULL,
                    FOREIGN KEY (element_id) REFERENCES elements (id)
                );
            '''

            fullfn = os.path.join(DirType.getDirPath(dirType), etype, ".sync-data")
            if os.path.exists(fullfn):
                conn = sqlite3.connect(fullfn)
                if Util.sqliteHasTables(conn, "last_update_time", "elements", "element_parts"):
                    break
                else:
                    conn.close()
                    if self._bReadOnly:
                        raise DataError("invalid database file \"%s\"" % (fullfn))
                    Util.forceDelete(fullfn)

            conn = sqlite3.connect("file:%s%s" % (fullfn, "?mode=ro" if self._bReadOnly else ""), uri=True)
            cursor = conn.cursor()
            cursor.executescript(createTableSql % ("main"))
            break

        # parent database
        while True:
            if self._libType == self.Type.USER:
                fullfn = os.path.join(DirType.getDirPath(DirType.SYSTEM), etype, ".sync-data")
                if os.path.exists(fullfn):
                    cursor.execute("ATTACH DATABASE '%s' AS sys" % (fullfn))
                    break

            # attach an in-memory database as "sys" so that the code can be simpler
            cursor.execute("ATTACH DATABASE ':memory:' AS sys")
            cursor.executescript(createTableSql % ("sys"))
            break

        self._dbConnDict[etype] = conn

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

    def __readSyncDataLastUpdateTime(self, dbConn):
        c = dbConn.cursor()
        c.execute('SELECT max(last_update_time) FROM last_update_time')
        ret = c.fetchall()
        if len(ret) > 0:
            return datetime.fromtimestamp(ret[0][0])
        else:
            return datetime.min











    def _loadSyncDataLastSyncTime(self, etype):
        if etype in self._syncDataLastUpdateTime:
            return

        # data in the latest storage directory is the latest one
        # fallback to parent storage directory if neccessary
        for p in reversed(self._paths):
            ret = self.__readSyncDataLastUpdateTimeFile(p)
            if ret is not None:
                self._syncDataLastUpdateTime[etype] = ret
                return

    def _loadSyncData(self, etype):
        if etype in self._syncData:
            return

        # data in the latest storage directory is the latest one
        # fallback to parent storage directory if neccessary
        for p in reversed(self._paths):
            ret = self.__readSyncDataFile(p, etype)
            if ret is not None:
                self._syncData[etype] = ret
                return

    def __readSyncDataLastUpdateTimeFile(self, path, etype):
        fullfn = os.path.join(path, etype, ".sync-data-last-update-time")
        try:
            buf = pathlib.Path(fullfn).read_text()
            return datetime.strptime(buf, "%Y-%m-%d %H:%M:%S")
        except FileNotFoundError:
            return None

    def __writeSyncDataLastUpdateTimeFile(self, path, etype, value):
        fullfn = os.path.join(path, etype, ".sync-data-last-update-time")
        pathlib.Path(fullfn).write_text(value.strftime("%Y-%m-%d %H:%M:%S"))

    def __deleteSyncDataLastUpdateTimeFile(self, path, etype):
        fullfn = os.path.join(path, etype, ".sync-data-last-update-time")
        Util.forceDelete(fullfn)

    def __readSyncDataFile(self, path, etype):
        fullfn = os.path.join(path, etype, ".sync-data")
        try:
            with open(fullfn, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return None

    def __writeSyncDataFile(self, path, etype, data):
        fullfn = os.path.join(path, etype, ".sync-data")
        pathlib.Path(fullfn).write_text(json.dumps(data, indent=4))  # FIXME: change to xz compressed file

    def __deleteSyncDataFile(self, path, etype):
        fullfn = os.path.join(path, etype, ".sync-data")
        Util.forceDelete(fullfn)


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
