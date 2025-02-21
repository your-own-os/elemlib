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

    def download_sync_data(self, etype, db_connection):
        assert etype == "game"

        c = db_connection.cursor()
        bSync = True
        lastUpdateTime = self._retrieveSyncDataLastUpdateTime()

        localLastUpdateTime = Handy.dbReadSyncDataLastUpdateTime(c, "sys", self.name)
        if localLastUpdateTime is not None and localLastUpdateTime >= lastUpdateTime:
            bSync = False

        if bSync:
            # FIXME
            pass

        sql = '''
            BEGIN TRANSACTION;
            DELETE FROM main.element_part WHERE from_datasrc = %s;
            DELETE FROM main.datasrc WHERE name = %s;
        ''' % (self.name, self.name)
        if bSync:
            pass
        sql += '''
            COMMIT;
        '''

        c.executescript(sql, (self.name, self.name, ))

    def download_element_part(self, etype, edatabase, eindex, pname, element_dir):
        assert etype == "game"

    def _retrieveSyncDataLastUpdateTime(self):
        return datetime.min


class ElementPartBackend(ElementPartBackendBase):

    def __init__(self, element_part):
        self._part = element_part

    def get_current_version(self):
        return "0"

    def download_content(self):
        gameName = None
        if True:
            eid = self._part._elem.edatabase + "/" + self._part._elem.eindex
            if eid in _idMap:
                gameName = _idMap[eid]
            else:
                assert self._part._elem.edatabase == "chinese-dos-games"
                gameName = self._part._elem.eindex

        url = mrget.target_urls("mirror://chinese-dos-games", protocols=["http", "https"], max_count=3)[0]

        tmpDir = os.path.join(self._part._elem.get_local_dir(), ".download")
        Util.forceMakeEmptyDir(tmpDir)

        jsonFile = os.path.join(tmpDir, "game.json")
        subprocess.check_call(["wget", "-q", "-O", jsonFile, os.path.join(url, os.path.basename(jsonFile))])

        jsonData = json.loads(pathlib.Path(jsonFile).read_text())

        coverFile = os.path.join(tmpDir, jsonData["coverFilename"])
        subprocess.check_call(["wget", "-q", "-O", coverFile, os.path.join(url, os.path.basename(coverFile))])

        gameFile = os.path.join(tmpDir, gameName + ".zip")
        subprocess.check_call(["wget", "-q", "-O", coverFile, os.path.join(url, os.path.basename(gameFile))])


_idMap = bidict({
    "igdb/richman-3": "大富翁3",
})





    @contextlib.contextmanager
    @staticmethod
    def mountHttpDir(url):
        if url.startswith("mirror://"):
            url = mrget.target_urls(url)[0]

        with tempfile.NamedTemporaryFile(delete_on_close=False) as tmpf:
            tmpf.write(b'')
            tmpf.close()
            with tempfile.TemporaryDirectory() as mntDir:
                subprocess.check_call(["httpdirfs", "--config", tmpf.name, url, mntDir])
                try:
                    yield mntDir
                finally:
                    subprocess.check_call(["umount", mntDir])
