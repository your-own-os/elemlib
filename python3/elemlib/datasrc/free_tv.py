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


import mrget
from datetime import datetime
from .._util import Util
from .._datasrc import DataSourceBase


class DataSource(DataSourceBase):

    @property
    def name(self):
        return "free-tv"

    @property
    def description(self):
        return "Free-TV"

    @property
    def homepage(self):
        return "https://github.com/Free-TV/IPTV"

    @property
    def supported_etypes(self):
        return ["ipvt-live-source"]

    @property
    def supported_dir_types(self):
        return ["system", "user"]

    def get_priority(self, etype):
        assert etype in self.supported_etypes
        return 9000

    def retrieve_sync_data_last_update_time(self, etype):
        assert etype in self.supported_etypes
        return datetime.min

    def update_sync_data(self, etype, db_conn) -> None:
        url = mrget.target_urls("mirror://github-usercontent/Free-TV/IPTV/master/playlist.m3u8")

    def get_element_part_url(self, etype, eindex, pname):
        assert False

    def test_element_part_url(self, etype, eindex, pname):
        assert False

    def is_element_part_cache_update_needed(self, etype, eindex, pname):
        assert False

    def get_element_part_cache_last_update_time(self, etype, eindex, pname):
        assert False

    def get_element_part_cache_local_path(self, etype, eindex, pname):
        assert False

    def cache_element_part(self, etype, eindex, pname, cache_time):
        assert False

    def uncache_element_part(self, etype, eindex, pname):
        assert False

    def clean(self, etype, all_cache=False):
        if not all_cache:
            # FIXME: how to find redundant files?
            pass
        else:
            Util.forceDelete(self._cacheDir)
