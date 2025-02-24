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
import mrget
import bidict
import shutil
import functools
import subprocess
from datetime import datetime
from .._util import Util
from .._handy import Handy
from .._ebase import DataSourceBase, SyncDataBackendBase, ElementPartBackendBase


class DataSource(DataSourceBase):

    def __init__(self, tmp_dir):
        self._tmpDir = tmp_dir

    @property
    def name(self):
        return "librungame-repacks"

    @property
    def description(self):
        return "Game Repacks for librungame"

    @property
    def homepage(self):
        return ""

    @property
    def supported_etypes(self):
        return ["game"]

    @property
    def supported_dir_types(self):
        return ["system", "user"]

    @functools.cache
    def get_sync_data_backend(self, etype):
        assert etype == "game"
        return SyncDataBackend(self)

    @functools.cache
    def get_element_part_backend(self, etype, edatabase, eindex, pname):
        assert etype == "game"
        return ElementPartBackend()


class SyncDataBackend(SyncDataBackendBase):

    def __init__(self, datasrc):
        self._datasrc = datasrc

    @property
    def from_datasrc(self):
        return self._datasrc

    def retrieve_last_update_time(self, etype):
        return datetime.min

    def update(self, etype, db_cursor):
        url = mrget.target_urls("mirror://librungame-repacks", protocols=["http", "https"], max_count=3)[0]
        with Util.mountHttpDir(url, parentDir=self._datasrc._tmpDir) as mntDir:
            db_cursor.execute("BEGIN TRANSACTION")
            try:
                Handy.dbDeleteSyncData(c, "main", obj.name)
                for fn in os.listdir(mntDir):
                    edatabase, eindex = _idMap.reverse[fn]
                    db_cursor.execute('''
                        INSERT INTO main.element_part (edatabase, eindex, pname, embed_parts, from_datasrc) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                    ''' % (edatabase, eindex, "main", "", self._datasrc.name))

                db_cursor.execute("COMMIT")
            except BaseException:
                db_cursor.execute("ROLLBACK")
                raise


class ElementPartBackend(ElementPartBackendBase):

    def __init__(self, datasrc):
        self._datasrc = datasrc

    @property
    def from_datasrc(self):
        return self._datasrc

    def match(self, element_part):
        gameName = _idMap[(element_part._elem.edatabase, element_part._elem.eindex)]
        gameFullfn = os.path.join(element_part._elem.get_local_dir(), gameName + ".7z")
        return os.path.exists(gameFullfn)

    def get_url(self, element_part):
        if element_part.pname == "main":
            gameName = _idMap[(element_part._elem.edatabase, element_part._elem.eindex)]
            url = os.path.join("mirror://chinese-dos-games", gameName, gameName + ".7z")
            url = mrget.target_urls(url, protocols=["http", "https"], max_count=3)[0]
            return url
        else:
            return None

    def is_usable(self, element_part, element_usage):
        return not self.match(element_part)

    def is_update_needed(self, element_part, element_usage):
        return not self.match(element_part)

    def update(self, element_part, element_usage):
        gameName = _idMap[(element_part._elem.edatabase, element_part._elem.eindex)]

        url = mrget.target_urls("mirror://librungame-repacks", protocols=["http", "https"], max_count=3)[0]

        # use tmpDir to make sure the update operation is atomic
        tmpDir = os.path.join(element_part._elem.get_local_dir(), ".update")
        Util.forceMakeEmptyDir(tmpDir)

        gameFile = os.path.join(tmpDir, gameName + ".7z")
        subprocess.check_call(["wget", "-q", "-O", gameFile, os.path.join(url, gameName, gamename + ".7z")])

        dstGameFile = os.path.join(element_part._elem.get_local_dir(), gameName + ".7z")
        shutil.move(gameFile, dstGameFile)

        os.rmdir(tmpDir)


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
