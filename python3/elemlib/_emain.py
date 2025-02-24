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
import json
import shutil
import sqlite3
import pathlib
import fnmatch
import tempfile
import functools
from datetime import datetime
from ._util import Util
from ._handy import Handy, DataError, InvalidCachedElement
from ._ebase import Element, ElementPartBase


class Library:

    def __init__(self, system_library_or_user_library=False, read_only=False, element_usage=None, tmp_dir=None):
        self._libType = system_library_or_user_library
        self._bReadOnly = read_only
        self._elementUsage = element_usage
        self._tmpDir = tmp_dir if tmp_dir is not None else tempfile.mkdtemp()

        # self._dataSrcDict
        self._dataSrcDict = {}
        if True:
            selfDir = os.path.dirname(os.path.realpath(__file__))
            for fn in os.listdir(os.path.join(selfDir, "edatasrc")):
                if fn == "__init__.py" or not fn.endswith(".py"):
                    continue
                modname = fn[:-3]    # remove ".py" extension
                exec("from .edatasrc.%s import DataSource" % (modname))
                self._dataSrcDict[modname] = eval("DataSource(os.path.join(self._tmpDir, modname))")

        # self._dbConnDict
        self._dbConnDict = {}

    def dispose(self):
        shutil.rmtree(self._tmpDir)
        del self._dbConnDict
        del self._dataSrcDict
        del self._tmpDir
        del self._elementUsage
        del self._bReadOnly
        del self._libType

    def is_sync_needed(self, etype):
        self._ensureDbConn(etype)

        for obj in self._dataSrcDict.values():
            if etype in obj.supported_etypes:
                localLastUpdateTime = Handy.dbReadSyncDataLastUpdateTime(self._dbConnDict[etype].cursor(), "tmp", obj.name)
                if localLastUpdateTime is None or obj.retrieve_sync_data_last_update_time() > localLastUpdateTime:
                    return True
        return False

    def sync(self, etype):
        self._ensureDbConn(etype)

        c = self._dbConnDict[etype].cursor()
        for obj in self._dataSrcDict.values():
            if etype in obj.supported_etypes:
                syncDataBackend = obj.get_sync_data_backend(etype)
                dt = syncDataBackend.retrieve_last_update_time(etype)
                c.execute("BEGIN TRANSACTION")
                try:
                    dt2 = Handy.dbReadSyncDataLastUpdateTime(c, "sys", obj.name)
                    if dt2 is not None and dt2 >= dt:
                        Handy.dbDeleteSyncData(c, "main", obj.name)
                        c.execute("COMMIT")
                        continue
                    dt2 = Handy.dbReadSyncDataLastUpdateTime(c, "main", obj.name)
                    if dt2 is not None and dt2 >= dt:
                        c.execute("COMMIT")
                        continue
                    syncDataBackend.update(etype, c)
                    c.dbWriteSyncDataLastUpdateTime(c, "main", obj.name, dt)
                    c.execute("COMMIT")
                except BaseException:
                    c.execute("ROLLBACK")
                    raise

    def has_element(self, etype, edatabase, eindex, element_usage=None):
        self._ensureDbConn(etype)

        c = self._dbConnDict[etype].cursor()
        c.execute('''
            SELECT p.edatabase, p.eindex
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE p.from_datasrc = d.name AND p.db = d.db AND p.edatabase = ? AND p.eindex = ?
        ''', (edatabase, eindex, ))
        if c.fetchone() is None:
            return False

        element_usage = Handy.elementUsageMerge(self._elementUsage, element_usage)
        if element_usage is not None:
            e = Element(self, etype, edatabase, eindex)
            if not e.is_usable(element_usage):
                return False

        return True

    def get_element(self, etype, edatabase, eindex, element_usage=None):
        assert self.has_element(etype, edatabase, eindex, element_usage)
        return Element(self, etype, edatabase, eindex)

    def get_elements(self, etype, edatabase, eindex, element_usage=None):
        self._ensureDbConn(etype)

        element_usage = Handy.elementUsageMerge(self._elementUsage, element_usage)

        ret = []
        for ed, ei in self._iterateSyncDataElements(etype):
            if not fnmatch.fnmatch(ed, edatabase) or not fnmatch.fnmatch(ei, eindex):
                continue
            e = Element(self, etype, ed, ei)
            if element_usage is None or e.is_usable(element_usage):
                ret.append(e)
        return ret

    def clean(self):
        if not self._libType:
            # delete old sync data in user directory
            for etype in Handy.getAllElementTypes():
                if not os.path.exists(os.path.join(Handy.USER_DIR, etype, ".sync-data")):
                    # database file does not exist, no clean is needed
                    continue
                self._ensureDbConn(etype)
                c = self._dbConnDict[etype].cursor()
                for obj in self._dataSrcDict.values():
                    if etype in obj.supported_etypes:
                        dt = obj.retrieve_sync_data_last_update_time(etype)
                        dt2 = Handy.dbReadSyncDataLastUpdateTime(c, "sys", obj.name)
                        if dt2 is not None and dt2 >= dt:
                            c.execute("BEGIN TRANSACTION")
                            try:
                                Handy.dbDeleteSyncData(c, "main", obj.name)
                                c.execute("COMMIT")
                            except BaseException:
                                c.execute("ROLLBACK")
                                raise

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.dispose()

    def _ensureDir(self, etype):
        pathList = []
        pathList.append(Handy.SYSTEM_DIR if self._libType else Handy.USER_DIR)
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
            baseDir = Handy.SYSTEM_DIR if self._libType else Handy.USER_DIR

            fullfn = os.path.join(baseDir, etype, ".sync-data")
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
                CREATE TABLE element_part (
                    edatabase TEXT NOT NULL,
                    eindex TEXT NOT NULL,
                    pname TEXT NOT NULL,
                    embed_parts TEXT NOT NULL DEFAULT "",
                    private_data TEXT,
                    from_datasrc TEXT NOT NULL,
                    PRIMARY KEY (edatabase, eindex, pname, from_datasrc)
                );
            ''')
            break

        # parent database and union-view
        # SELECT should happen in tmp.*
        while True:
            s = " UNION ALL ".join(["SELECT '%s' AS datasrc, %d AS priority" % (obj.name, obj.priority) for obj in self._dataSrcDict.values()])

            if not self._libType:
                fullfn = os.path.join(Handy.SYSTEM_DIR, etype, ".sync-data")
                if os.path.exists(fullfn):
                    cursor.execute("ATTACH DATABASE '%s' AS sys" % (fullfn))
                    cursor.executescript('''
                        WITH
                            _valid_datasrc_key (
                                SELECT name, db, MAX(last_update_time)
                                    FROM (
                                        SELECT sys.*, 'sys' AS db FROM sys.datasrc
                                        UNION ALL
                                        SELECT sys.*, 'main' AS db FROM main.datasrc
                                    )
                                    GROUP BY datasrc, db
                            ),
                            _datasrc_priority (
                                %s
                            )
                        CREATE TEMP VIEW tmp.datasrc AS
                            SELECT *
                                FROM (
                                    SELECT sys.*, priority, 'sys' AS db FROM sys.datasrc, _datasrc_priority WHERE sys.datasrc.name = _datasrc_priority.datasrc
                                    UNION ALL
                                    SELECT sys.*, priority, 'main' AS db FROM main.datasrc, _datasrc_priority WHERE main.datasrc.name = _datasrc_priority.datasrc
                                )
                                WHERE (name, db, last_update_time) IN _valid_datasrc_key;
                        CREATE TEMP VIEW tmp.element_part AS
                            SELECT *, 'sys' AS db FROM sys.element_part
                            UNION ALL
                            SELECT *, 'main' AS db FROM main.element_part;
                    ''' % (s))
                    break

            cursor.executescript('''
                WITH
                    _valid_datasrc_key (
                        SELECT datasrc, 'sys' AS db, MAX(last_update_time)
                            FROM sys.datasrc
                            GROUP BY datasrc, db
                    ),
                    _datasrc_priority (
                        %s
                    )
                CREATE TEMP VIEW tmp.datasrc AS
                    SELECT sys.*, priority, 'sys' AS db
                        FROM sys.datasrc, _datasrc_priority
                        WHERE sys.datasrc.name = _datasrc_priority.datasrc
                            AND (name, db, last_update_time) IN _valid_datasrc_key;
                CREATE TEMP VIEW tmp.element_part AS
                    SELECT *, 'sys' AS db FROM sys.element_part;
            ''' % (s))
            break

        self._dbConnDict[etype] = conn

    def _iterateSyncDataElements(self, etype):
        c = self._dbConnDict[etype].cursor()
        c.execute('''
            SELECT DISTINCT p.edatabase, p.eindex
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE p.from_datasrc = d.name AND p.db = d.db
        ''')
        row = c.fetchone()
        while row is not None:
            yield (row['edatabase'], row['eindex'])
            row = c.fetchone()

    def _iterateNeededParts(self, etype, edatabase, eindex, element_usage):
        if element_usage is None:
            return True
        # FIXME
        return False
