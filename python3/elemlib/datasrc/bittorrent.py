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
import mrget
import pathlib
from datetime import datetime
from .._util import Util
from .._handy import Handy
from .._datasrc import DataSourceBase


class DataSource(DataSourceBase):

    def __init__(self, tmpDir):
        self._tmpDir = tmpDir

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

    def get_priority(self, etype):
        assert etype in self.supported_etypes
        return 9000

    def map_element(self, etype, esource, eindex):
        assert etype in self.supported_etypes
        return None

    def map_element_reverse(self, etype, eindex):
        assert etype in self.supported_etypes
        return []

    def retrieve_sync_data_last_update_time(self, etype):
        assert etype in self.supported_etypes
        return datetime.min

    def update_sync_data(self, etype, db_conn):
        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]
        with Util.mountHttpDir(url, parentDir=self._datasrc._tmpDir) as mntDir:
            with db_conn:
                Handy.dbSyncDataDelete(c, "main", obj.name)
                for fn in os.listdir(mntDir):
                    jsonData = json.loads(pathlib.Path(os.path.join(mntDir, "game.json")).read_text())
                    if fn in _idMap.reverse:
                        esource, eindex = _idMap.reverse[fn]
                    else:
                        esource, eindex = "chinese-dos-games", fn
                    conn.execute('''
                        INSERT INTO main.element_part (esource, eindex, pname, from_datasrc) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                    ''' % (esource, eindex, "main", self._datasrc.name))

    def get_element_part_url(self, etype, eindex, pname):
        assert etype in self.supported_etypes

    def test_element_part_url(self, etype, eindex, pname):
        assert etype in self.supported_etypes
        assert False

    def is_element_part_cache_update_needed(self, etype, eindex, pname):
        assert etype in self.supported_etypes

    def get_element_part_cache_last_update_time(self, etype, eindex, pname):
        assert etype in self.supported_etypes

    def get_element_part_cache_local_path(self, etype, eindex, pname):
        assert etype in self.supported_etypes

    def cache_element_part(self, etype, eindex, pname, cache_time):
        assert etype in self.supported_etypes

    def uncache_element_part(self, etype, eindex, pname):
        assert etype in self.supported_etypes

    def clean(self, etype, all_cache=False):
        assert etype in self.supported_etypes

        if not all_cache:
            # FIXME: how to find redundant files?
            pass
        else:
            Util.forceDelete(self._cacheDir)
