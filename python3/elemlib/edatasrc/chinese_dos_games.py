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
import bidict
from datetime import datetime
from .._handy import Handy
from .._ebase import DataSourceBase, ElementPartBackendBase


class DataSource(DataSourceBase):

    def __init__(self, tmpDir):
        self._tmpDir = tmpDir

    @property
    def name(self):
        return "chinese-dos-games"

    @property
    def description(self):
        return ""

    @property
    def homepage(self):
        return ""

    @property
    def supported_etypes(self):
        return ["game"]

    @property
    def supported_dir_types(self):
        return ["system", "user"]

    @property
    def retrieve_sync_data_last_update_time(self):
        return datetime.min

    def download_sync_data(self, etype, db_cursor):
        assert etype == "game"

        infoList = []
        if True:
            url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]
            with Util.mountHttpDir(url, parentDir=self._tmpDir) as mntDir:
                for fn in os.listdir(mntDir):
                    with TempChdir(os.path.join(mntDir, fn)):
                        jsonData = json.loads(pathlib.Path("game.json").read_text())
                        info = {
                            "edatabase": "chinese-dos-games",
                            "eindex": fn,
                            "pname": "main",
                            "embed_parts": "",
                            "from_datasrc": self.name,
                        }
                        if fn in _idMap.reverse:
                            info["edatabase"], info["eindex"] = _idMap.reverse[fn].split("/")
                        infoList.append(info)

        sql = ""
        for info in infoList:
            sql += '''
                INSERT INTO main.element_part (edatabase, eindex, pname, version, embed_parts, from_datasrc) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
            ''' % (info["edatabase"], info["eindex"], info["pname"], "0", info["embed_parts"], self.name)
        db_cursor.executescript(sql)

    def download_element_part(self, etype, edatabase, eindex, pname, element_dir):
        assert etype == "game"

    def _retrieveSyncDataLastUpdateTime(self):
        return datetime.min


class ElementPartBackend(ElementPartBackendBase):

    def get_current_version(self, element_part):
        return "0"

    def download_content(self, element_part):
        gameName = None
        if True:
            eid = element_part._elem.edatabase + "/" + element_part._elem.eindex
            if eid in _idMap:
                gameName = _idMap[eid]
            else:
                assert element_part._elem.edatabase == "chinese-dos-games"
                gameName = element_part._elem.eindex

        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]

        # use tmpDir to make sure the download operation is atomic
        tmpDir = os.path.join(element_part._elem.get_local_dir(), ".download")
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
    "igdb/richman-3": "大富翁3",
})
