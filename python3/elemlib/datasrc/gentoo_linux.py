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
import shutil
import pathlib
import subprocess
from datetime import datetime
from .._util import Util
from .._handy import Handy
from .._ebase import DataSourceBase


class DataSource(DataSourceBase):

    def __init__(self, tmpDir):
        self._tmpDir = tmpDir

    @property
    def name(self):
        return "gentoo-linux"

    @property
    def description(self):
        return "Installed element on Gentoo Linux"

    @property
    def homepage(self):
        return ""

    @property
    def supported_etypes(self):
        return ["game"]

    @property
    def supported_dir_types(self):
        return ["system", "user"]

    def get_priority(self, etype):
        return 9000

    def map_element(self, etype, esource, eindex):
        return None

    def map_element_reverse(self, etype, eindex):
        return []

    def retrieve_sync_data_last_update_time(self, etype):
        return datetime.min

    def update_sync_data(self, etype, db_conn):
        with db_conn:
            Handy.dbSyncDataDelete(db_conn, "main", self.name)
            for 
                db_conn.execute('''
                    INSERT INTO main.element_part (esource, eindex, pname) VALUES (?, ?, ?);
                ''', (self.name, fn, "main", ))

    def get_element_part_url(self, etype, eindex, pname):
        return None

    def test_element_part_url(self, etype, eindex, pname):
        return False

    def is_element_part_cache_update_needed(self, etype, eindex, pname):
        return False

    def get_element_part_cache_last_update_time(self, etype, eindex, pname):
        return None

    def get_element_part_cache_local_path(self, etype, eindex, pname):
        assert False

    def cache_element_part(self, etype, eindex, pname, cache_time):
        # do nothing
        pass

    def uncache_element_part(self, etype, eindex, pname):
        # do nothing
        pass

    def clean(self, etype, all_cache=False):
        # do nothing
        pass


_idMap = bidict({
    ("igdb", "ah-64-apache-air-assault")         : "ah-64-apache-air-assault",
    ("igdb", "beach-head-2002")                  : "beachhead2002",
    ("igdb", "call-of-duty")                     : "call-of-duty",
    ("igdb", "call-of-duty-2")                   : "call-of-duty2",
    ("igdb", "dcs-world")                        : "dcs-world",
    ("igdb", "grand-theft-auto-iii")             : "gta3",
    ("igdb", "grand-theft-auto-san-andreas")     : "gta3-san-andreas",
    ("igdb", "grand-theft-auto-vice-city")       : "gta3-vice-city",
    ("igdb", "the-need-for-speed")               : "need-for-speed",
    ("igdb", "need-for-speed-ii")                : "need-for-speed2",
    ("igdb", "need-for-speed-iii-hot-pursuit")   : "need-for-speed3",
    ("igdb", "need-for-speed-high-stakes")       : "need-for-speed4",
    ("igdb", "need-for-speed-porsche-unleashed") : "need-for-speed5",
    ("igdb", "need-for-speed-hot-pursuit-2")     : "need-for-speed6",
    ("igdb", "need-for-speed-underground-2")     : "need-for-speed8",
    ("igdb", "need-for-speed-most-wanted")       : "need-for-speed9",
    ("igdb", "need-for-speed-carbon")            : "need-for-speed10",
    ("igdb", "neighbours-from-hell--1")          : "neighbours-from-hell",
    ("igdb", "plants-vs-zombies-goty-edition")   : "plants-vs-zombies",             # there's a plants-vs-zombies in igdb
    ("igdb", "starcraft")                        : "starcraft",
})
