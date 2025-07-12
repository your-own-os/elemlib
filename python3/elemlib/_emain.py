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
import shutil
import sqlite3
import fnmatch
import tempfile
from ._util import Util
from ._handy import Handy, DataError
from ._element import Element


class Library:

    def __init__(self, system_library_or_user_library=False, read_only=False, tmp_dir=None):
        self._bSysOrUser = system_library_or_user_library
        self._bReadOnly = read_only
        self._tmpDir = tmp_dir if tmp_dir is not None else tempfile.mkdtemp()

        self._dataSrcDict = {}
        if True:
            selfDir = os.path.dirname(os.path.realpath(__file__))
            for fn in os.listdir(os.path.join(selfDir, "esource")):
                if fn == "__init__.py" or not fn.endswith(".py"):
                    continue
                modname = fn[:-3]    # remove ".py" extension
                exec("from .esource.%s import DataSource" % (modname))
                self._dataSrcDict[modname] = eval("DataSource(os.path.join(self._tmpDir, modname))")

        self._dbConnDict = {}

    def dispose(self):
        shutil.rmtree(self._tmpDir)
        del self._dbConnDict
        del self._dataSrcDict
        del self._tmpDir
        del self._bReadOnly
        del self._bSysOrUser

    def is_sync_needed(self, etype):
        conn = self._ensureDbConn(etype)
        for obj in Handy.dataSrcFilterByEType(self._dataSrcDict, etype):
            localLastUpdateTime = Handy.dbSyncDataReadLastUpdateTime(conn, "tmp", obj.name)
            if localLastUpdateTime is None or obj.retrieve_sync_data_last_update_time() > localLastUpdateTime:
                return True
        return False

    def sync(self, etype):
        conn = self._ensureDbConn(etype)
        for obj in Handy.dataSrcFilterByEType(self._dataSrcDict, etype):
            dt = obj.retrieve_sync_data_last_update_time(etype)
            with conn:
                dt2 = Handy.dbSyncDataReadLastUpdateTime(conn, "sys", obj.name)
                if dt2 is not None and dt2 >= dt:
                    Handy.dbSyncDataDelete(conn, "main", obj.name)
                    continue
                dt2 = Handy.dbSyncDataReadLastUpdateTime(conn, "main", obj.name)
                if dt2 is not None and dt2 >= dt:
                    continue
                obj.update_sync_data(etype, conn)
                Handy.dbSyncDataWriteLastUpdateTime(conn, "main", obj.name, dt)

    def normalize_element_id(self, etype, esource, eindex):
        return Handy.elemGetMaxPriorityElementId(self._dataSrcDict, etype, esource, eindex)

    def has_element(self, etype, esource, eindex):
        conn = self._ensureDbConn(etype)
        esource, eindex = Handy.elemGetMaxPriorityElementId(self._dataSrcDict, etype, esource, eindex)
        elementIdList = Handy.elemGetAllElementIdList(self._dataSrcDict, etype, esource, eindex)
        return self._hasAnyElement(conn, elementIdList)

    def get_element(self, etype, esource, eindex):
        conn = self._ensureDbConn(etype)
        esource, eindex = Handy.elemGetMaxPriorityElementId(self._dataSrcDict, etype, esource, eindex)
        elementIdList = Handy.elemGetAllElementIdList(self._dataSrcDict, etype, esource, eindex)
        assert self._hasAnyElement(conn, elementIdList)
        return Element(self, etype, esource, eindex, elementIdList)

    def get_elements(self, etype, esource, eindex_wildcard):
        conn = self._ensureDbConn(etype)

        elemIdSet = set()
        if True:
            c = conn.execute('''
                SELECT p.esource, p.eindex
                    FROM tmp.element_part AS p, tmp.datasrc AS d
                    WHERE p.esource = d.name AND p.db = d.db
            ''')
            row = c.fetchone()
            while row is not None:
                if (esource == "*" or row['esource'] == esource) and fnmatch.fnmatch(row['eindex'], eindex_wildcard):
                    esource, eindex = Handy.elemGetMaxPriorityElementId(self._dataSrcDict, etype, row['esource'], row['eindex'])
                    elemIdSet.add((esource, eindex))
                row = c.fetchone()
            assert len(elemIdSet) > 0

        ret = []
        for esource, eindex in elemIdSet:
            elementIdList = Handy.elemGetAllElementIdList(self._dataSrcDict, etype, esource, eindex)
            ret.append(Element(self, etype, esource, eindex, elementIdList))
        return ret

    def clean(self, etype, all_cache=False):
        # delete sync data in user directory that is older than in system directory
        if not self._bSysOrUser:
            conn = self._ensureDbConn(etype, bNoCreate=True)
            if conn is not None:
                for obj in self._dataSrcDict.values():
                    if etype in obj.supported_etypes:
                        dt = obj.retrieve_sync_data_last_update_time(etype)
                        with conn:
                            dt2 = Handy.dbSyncDataReadLastUpdateTime(conn, "sys", obj.name)
                            if dt2 is not None and dt2 >= dt:
                                Handy.dbSyncDataDelete(conn, "main", obj.name)

        # delete redundant files for each data source, or delete all files for each data source
        for obj in self._dataSrcDict.values():
            obj.clean(etype, all_cache=all_cache)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.dispose()

    def _ensureDbConn(self, etype, bNoCreate=False):
        if etype in self._dbConnDict:
            return self._dbConnDict[etype]

        # current database
        conn = None
        while True:
            baseDir = Handy.SYSTEM_DIR if self._bSysOrUser else Handy.USER_DIR
            if not os.path.exists(baseDir):
                if bNoCreate:
                    return None
                os.makedirs(baseDir)
            # FIXME: should ensure mode
            pass

            fullfn = os.path.join(baseDir, "%s.metadata" % (etype))
            if os.path.exists(fullfn):
                conn = sqlite3.connect(fullfn)
                if Util.sqliteCheckTables(conn, self._getCreateTableSql()):
                    break
                else:
                    conn.close()
                    if self._bReadOnly:
                        raise DataError("invalid database file \"%s\"" % (fullfn))
                    Util.forceDelete(fullfn)
                    if bNoCreate:
                        return None
            else:
                if bNoCreate:
                    return None

            conn = sqlite3.connect("file:%s%s" % (fullfn, "?mode=ro" if self._bReadOnly else ""), uri=True)
            conn.executescript(self._getCreateTableSql())
            break

        # parent database and union-view
        # SELECT should happen in tmp.*
        while True:
            s = " UNION ALL ".join(["SELECT '%s' AS datasrc, %d AS priority" % (x.name, x.get_priority(etype)) for x in self._dataSrcDict.values()])

            if not self._bSysOrUser:
                fullfn = os.path.join(Handy.SYSTEM_DIR, "%s.metadata" % (etype))
                if os.path.exists(fullfn):
                    conn.execute("ATTACH DATABASE '%s' AS sys" % (fullfn))
                    conn.executescript('''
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

            conn.executescript('''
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
        return conn

    @staticmethod
    def _hasAnyElement(conn, elementIdList):
        for esource, eindex in elementIdList:
            c = conn.execute('''
                SELECT p.esource, p.eindex
                    FROM tmp.element_part AS p
                    WHERE p.esource = d.name AND p.db = d.db AND p.esource = ? AND p.eindex = ?
            ''', (esource, eindex, ))
            if c.fetchone() is not None:
                return True
        return False

    def _getCreateTableSql(self):
        return '''
            CREATE TABLE datasrc (
                name TEXT,
                last_update_time INTEGER NOT NULL,      -- as unix epoch, unit: second
                PRIMARY KEY (name)
            );
            CREATE TABLE element_part (
                esource TEXT NOT NULL,
                eindex TEXT NOT NULL,
                pname TEXT NOT NULL,
                PRIMARY KEY (esource, eindex, pname)
            );
        '''
