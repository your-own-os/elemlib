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
from datetime import datetime
from .._ebase import DataSourceBase, SyncDataBackendBase, ElementPartBackendBase


class DataSource(DataSourceBase):

    @property
    def name(self):
        return "bittorrent"

    @property
    def description(self):
        return "Bittorrent Network"

    @property
    def homepage(self):
        return ""

    @property
    def supported_etypes(self):
        return ["movie", "tv-show"]

    @property
    def supported_dir_types(self):
        return ["system", "user"]

    @property
    def retrieve_sync_data_last_update_time(self):
        assert False

    @functools.cache
    def get_sync_data_backend(self, etype):
        assert etype in self.supported_etypes
        return SyncDataBackend(self)

    @functools.cache
    def get_element_part_backend(self, etype, edatabase, eindex, pname):
        assert etype in self.supported_etypes
        return ElementPartBackend()


class SyncDataBackend(SyncDataBackendBase):

    def __init__(self, datasrc):
        self._datasrc = datasrc

    def retrieve_last_update_time(self, etype):
        return datetime.min

    def download(self, etype, db_cursor):
        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]
        with Util.mountHttpDir(url, parentDir=self._datasrc._tmpDir) as mntDir:
            db_cursor.execute("BEGIN TRANSACTION")
            try:
                Handy.dbDeleteSyncData(c, "main", obj.name)
                for fn in os.listdir(mntDir):
                    jsonData = json.loads(pathlib.Path(os.path.join(mntDir, "game.json")).read_text())
                    if fn in _idMap.reverse:
                        edatabase, eindex = _idMap.reverse[fn]
                    else:
                        edatabase, eindex = "chinese-dos-games", fn
                    db_cursor.execute('''
                        INSERT INTO main.element_part (edatabase, eindex, pname, version, embed_parts, from_datasrc) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                    ''' % (edatabase, eindex, "main", "0", "", self._datasrc.name))

                db_cursor.execute("COMMIT")
            except BaseException:
                db_cursor.execute("ROLLBACK")
                raise
