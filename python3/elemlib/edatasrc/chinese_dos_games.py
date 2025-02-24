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
import bidict
import shutil
import pathlib
import functools
import subprocess
from datetime import datetime
from .._util import Util
from .._handy import Handy
from .._ebase import DataSourceBase, SyncDataBackendBase, ElementPartBackendBase


class DataSource(DataSourceBase):

    def __init__(self, tmpDir):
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
        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]
        with Util.mountHttpDir(url, parentDir=self._datasrc._tmpDir) as mntDir:
            db_cursor.execute("BEGIN TRANSACTION")
            try:
                Handy.dbDeleteSyncData(db_cursor, "main", self._datasrc.name)
                for fn in os.listdir(mntDir):
                    jsonData = json.loads(pathlib.Path(os.path.join(mntDir, "game.json")).read_text())
                    if fn in _idMap.reverse:
                        edatabase, eindex = _idMap.reverse[fn]
                    else:
                        edatabase, eindex = "chinese-dos-games", fn
                    db_cursor.execute('''
                        INSERT INTO main.element_part (edatabase, eindex, pname, embed_parts, from_datasrc) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                    ''' % (edatabase, eindex, "main", "thumbnail", self._datasrc.name))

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
        assert element_part.pname in ["main", "thumbernail"]
        gameName = _getGameName(element_part)
        gameFullfn = os.path.join(element_part._elem.get_local_dir(), gameName + ".zip")
        return os.path.exists(gameFullfn)

    def get_url(self, element_part):
        if element_part.pname == "main":
            gameName = _getGameName(element_part)
            url = os.path.join("mirror://chinese-dos-games", gameName, gameName + ".zip")
            url = mrget.target_urls(url, protocols=["http", "https"], max_count=3)[0]
            return url
        else:
            return None

    def is_usable(self, element_part, element_usage):
        return not self.match(element_part)

    def is_update_needed(self, element_part, element_usage):
        return not self.match(element_part)

    def update(self, element_part, element_usage):
        gameName = _getGameName(element_part)
        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]

        # use tmpDir to make sure the update operation is atomic
        tmpDir = os.path.join(element_part._elem.get_local_dir(), ".update")
        Util.forceMakeEmptyDir(tmpDir)

        jsonFile = os.path.join(tmpDir, "game.json")
        subprocess.check_call(["wget", "-q", "-O", jsonFile, os.path.join(url, os.path.basename(jsonFile))])

        jsonData = json.loads(pathlib.Path(jsonFile).read_text())

        coverFile = os.path.join(tmpDir, jsonData["coverFilename"])
        subprocess.check_call(["wget", "-q", "-O", coverFile, os.path.join(url, os.path.basename(coverFile))])

        gameFile = os.path.join(tmpDir, gameName + ".zip")
        subprocess.check_call(["wget", "-q", "-O", coverFile, os.path.join(url, os.path.basename(gameFile))])

        dstJsonFile = os.path.join(element_part._elem.get_local_dir(), "game.json")
        shutil.move(jsonFile, dstJsonFile)

        dstCoverFile = os.path.join(element_part._elem.get_local_dir(), jsonData["coverFilename"])
        shutil.move(coverFile, dstCoverFile)

        dstGameFile = os.path.join(element_part._elem.get_local_dir(), gameName + ".zip")
        shutil.move(gameFile, dstGameFile)

        os.rmdir(tmpDir)


_idMap = bidict({
    ("igdb", "richman-3"): "大富翁3",
})


def _getGameName(element_part):
    gameName = _idMap.get((element_part._elem.edatabase, element_part._elem.eindex), None)
    if gameName is None:
        assert element_part._elem.edatabase == "chinese-dos-games"
        gameName = element_part._elem.eindex
    return gameName
