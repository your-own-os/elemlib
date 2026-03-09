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
from .._datasrc import DataSourceBase


class DataSource(DataSourceBase):

    def __init__(self, tmpDir):
        self._tmpDir = tmpDir

    @property
    def name(self):
        return self.__class__.__module__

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
        return 9000

    def map_element(self, etype, esource, eindex):
        if esource == "idgb":
            if eindex == "richman-3":
                return "大富翁3"
        return None

    def map_element_reverse(self, etype, eindex):
        if eindex == "大富翁3":
            return ["idgb", "richman-3"]
        return []

    def retrieve_sync_data_last_update_time(self, etype):
        return datetime.min

    def update_sync_data(self, etype, db_conn_rw):
        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]
        with Util.mountHttpDir(url, parentDir=self._tmpDir) as mntDir:
            with db_conn_rw:
                Handy.dbSyncDataDelete(db_conn_rw, "main", self.name)
                for fn in os.listdir(mntDir):
                    db_conn_rw.execute('''
                        INSERT INTO main.element_part (esource, eindex, pname, private_data) VALUES (?, ?, ?, ?);
                    ''', (self.name, fn, "main", os.path.join(url, fn, fn + ".zip")))
                    # FIXME: thumbnail?

    def get_element_part_url(self, etype, eindex, pname, db_conn_r):
        row = db_conn_r.execute('''
                    SELECT private_data FROM temp.element_part WHERE esource=? AND eindex=? AND pname=?;
                ''', (self.name, eindex, pname)).fetchone()
        return row[0]

    def is_element_part_cache_update_needed(self, dir_type, etype, eindex, pname, db_conn_r):
        return not self.is_element_part_cache_newest(dir_type, etype, eindex, pname, db_conn_r)
        
    def is_element_part_cache_newest(self, dir_type, etype, eindex, pname, db_conn_r):
        assert pname in self._supportedPartNames()
        return os.path.exists(self._gameFullfn(dir_type, eindex))   # we cache all parts together

    def get_element_part_cache_path_and_last_update_time(self, dir_type, etype, eindex, pname):
        assert pname in self._supportedPartNames()
        fullfn = self._gameFullfn(dir_type, eindex)
        if os.path.exists(fullfn):
            return (fullfn, datetime.fromtimestamp(os.path.getmtime(fullfn)))
        else:
            return (None, None)

    def cache_element_part(self, dir_type, etype, eindex, pname, cache_time):
        assert pname in self._supportedPartNames()

        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]
        cacheDir = self._cacheDir(dir_type)

        # use tmpDir to make sure the update operation is atomic
        tmpDir = os.path.join(cacheDir, ".update")
        Util.forceMakeEmptyDir(tmpDir)

        jsonFile = os.path.join(tmpDir, "game.json")
        subprocess.check_call(["wget", "-q", "-O", jsonFile, os.path.join(url, os.path.basename(jsonFile))])

        jsonData = json.loads(pathlib.Path(jsonFile).read_text())

        coverFile = os.path.join(tmpDir, jsonData["coverFilename"])
        subprocess.check_call(["wget", "-q", "-O", coverFile, os.path.join(url, os.path.basename(coverFile))])

        gameFile = os.path.join(tmpDir, eindex + ".zip")
        subprocess.check_call(["wget", "-q", "-O", coverFile, os.path.join(url, os.path.basename(gameFile))])

        dstJsonFile = os.path.join(cacheDir, eindex, "game.json")
        dstCoverFile = os.path.join(cacheDir, eindex, jsonData["coverFilename"])
        dstGameFile = os.path.join(cacheDir, eindex, eindex + ".zip")
        shutil.move(jsonFile, dstJsonFile)
        shutil.move(coverFile, dstCoverFile)
        shutil.move(gameFile, dstGameFile)

        # don't use finally, tmpDir is kept as is when exception occurs
        os.rmdir(tmpDir)

    def uncache_element_part(self, dir_type, etype, eindex, pname):
        if pname == "main":
            Util.forceDelete(self._gameFullfn(dir_type, eindex))
        elif pname == "thumbnail":
            pass
        else:
            assert False

    def clean(self, dir_type, etype, all_cache=False):
        if not all_cache:
            pass            # FIXME: how to find redundant files?
        else:
            Util.forceDelete(self._cacheDir(dir_type))

    def _supportedPartNames(self):
        return ["main", "thumbernail"]

    def _cacheDir(self, dir_type):
        if dir_type == "system":
            return "/var/cache/chinese-dos-games"
        else:
            return os.path.expanduser("~/.cache/chinese-dos-games")

    def _gameFullfn(self, dir_type, eindex):
        return os.path.join(self._cacheDir(dir_type), eindex, eindex + ".zip")
