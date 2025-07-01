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
        self._cacheDir = "/var/cache/chinese-dos-games"
        self._tmpDir = tmpDir

    @property
    def name(self):
        return "chinese-dos-games"

    @property
    def description(self):
        return "Chinese DOS games"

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
        assert etype == "game"
        return 9000

    def map_element(self, etype, esource, eindex):
        assert etype == "game"

        if esource == "idgb":
            if eindex == "richman-3":
                return "大富翁3"

        return None

    def map_element_reverse(self, etype, eindex):
        assert etype == "game"

        if eindex == "大富翁3":
            return ["idgb", "richman-3"]

        return []

    def retrieve_sync_data_last_update_time(self, etype):
        assert etype == "game"

        return datetime.min

    def update_sync_data(self, etype, db_conn):
        assert etype == "game"

        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]
        with Util.mountHttpDir(url, parentDir=self._tmpDir) as mntDir:
            with db_conn:
                Handy.dbSyncDataDelete(db_conn, "main", self.name)
                for fn in os.listdir(mntDir):
                    db_conn.execute('''
                        INSERT INTO main.element_part (esource, eindex, pname) VALUES (?, ?, ?);
                    ''', (self.name, fn, "main", ))

    def get_element_part_url(self, etype, eindex, pname):
        assert etype == "game"

        if pname == "main":
            url = os.path.join("mirror://chinese-dos-games", eindex, eindex + ".zip")
            url = mrget.target_urls(url, protocols=["http", "https"], max_count=3)[0]
            return url
        else:
            return None

    def test_element_part_url(self, etype, eindex, pname):
        assert False

    def is_element_part_cache_update_needed(self, etype, eindex, pname):
        assert etype == "game"
        assert pname in ["main", "thumbernail"]

        gameFullfn = os.path.join(self._cacheDir, eindex, eindex + ".zip")
        return not os.path.exists(gameFullfn)

    def get_element_part_cache_last_update_time(self, etype, eindex, pname):
        assert etype == "game"
        assert pname in ["main", "thumbernail"]

        gameFullfn = os.path.join(self._cacheDir, eindex, eindex + ".zip")
        if os.path.exists(gameFullfn):
            return datetime.fromtimestamp(os.getmtime(gameFullfn))
        else:
            return None

    def get_element_part_cache_local_path(self, etype, eindex, pname):
        assert etype == "game"
        assert pname in ["main", "thumbernail"]

        gameFullfn = os.path.join(self._cacheDir, eindex, eindex + ".zip")
        if os.path.exists(gameFullfn):
            return gameFullfn
        else:
            return None

    def cache_element_part(self, etype, eindex, pname, cache_time):
        assert etype == "game"
        assert pname in ["main", "thumbernail"]

        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]

        # use tmpDir to make sure the update operation is atomic
        tmpDir = os.path.join(self._cacheDir, ".update")
        Util.forceMakeEmptyDir(tmpDir)

        jsonFile = os.path.join(tmpDir, "game.json")
        subprocess.check_call(["wget", "-q", "-O", jsonFile, os.path.join(url, os.path.basename(jsonFile))])

        jsonData = json.loads(pathlib.Path(jsonFile).read_text())

        coverFile = os.path.join(tmpDir, jsonData["coverFilename"])
        subprocess.check_call(["wget", "-q", "-O", coverFile, os.path.join(url, os.path.basename(coverFile))])

        gameFile = os.path.join(tmpDir, eindex + ".zip")
        subprocess.check_call(["wget", "-q", "-O", coverFile, os.path.join(url, os.path.basename(gameFile))])

        dstJsonFile = os.path.join(self._cacheDir, eindex, "game.json")
        shutil.move(jsonFile, dstJsonFile)

        dstCoverFile = os.path.join(self._cacheDir, eindex, jsonData["coverFilename"])
        shutil.move(coverFile, dstCoverFile)

        dstGameFile = os.path.join(self._cacheDir, eindex, eindex + ".zip")
        shutil.move(gameFile, dstGameFile)

        os.rmdir(tmpDir)

    def uncache_element_part(self, etype, eindex, pname):
        assert etype == "game"
        assert pname in ["main", "thumbernail"]

        gameFullfn = os.path.join(self._cacheDir, eindex + ".7z")
        Util.forceDelete(gameFullfn)

    def clean(self, etype, all_cache=False):
        assert etype == "game"

        if not all_cache:
            # FIXME: how to find redundant files?
            pass
        else:
            Util.forceDelete(self._cacheDir)
