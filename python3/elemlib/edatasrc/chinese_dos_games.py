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
from .._handy import Handy
from .._edatasrc import DataSourceBase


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
        return "https://dos.lol"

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
        lastUpdateTime = self._retrieveSyncDataLastUpdateTime()
        bSync = True
        if True:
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

        db_connection.executescript(sql, (self.name, self.name, ))

    def download_element_part(self, etype, edatabase, eindex, pname, element_dir):
        pass

    def _retrieveSyncDataLastUpdateTime(self):
        return datatime.min


    def sync(self, common):
        repoDir = os.path.join(common.cache_dir, "repo")
        os.makedirs(repoDir, exist_ok=True)
        robust_layer.simple_git.pull(repoDir, reclone_on_failure=True, url="https://github.com/rwv/chinese-dos-games")

    def has_game(self, common, platform_name, game_name):
        data = self._parseGamesJson(common.cache_dir)
        if data is None:
            raise ProviderNotSynchronized(self.name)

        if platform_name != 'MS-DOS':
            return False
        if game_name not in data:
            return False
        return True

    def list_games(self, common):
        data = self._parseGamesJson(common.cache_dir)
        if data is None:
            raise ProviderNotSynchronized(self.name)

        ret = []
        for k, v in data.items():
            if k != v["identifier"]:
                raise BadProviderContent(self.name, "Bad data for game \"%s\" in data source \"%s\"" % (k, self.name))
            ret.append(('MS-DOS', k))
        return ret

    def get_game_info(self, common, platform_name, game_name):
        data = self._parseGamesJson(common.cache_dir)
        if data is None:
            raise ProviderNotSynchronized(self.name)

        if platform_name == 'MS-DOS':
            raise GameNotInProvider(self.name, platform_name, game_name)

        data = data.get(game_name)
        if data is None:
            raise GameNotInProvider(self.name, platform_name, game_name)

        ret = GameInfo.from_parameters(
            default_language="zh_CN",
            names=self._toNames(data),
            release_year=ret.get("releaseYear"),
            files=self._toFiles(data, common.cache_dir)
        )
        return ret

    def _parseGamesJson(self, cacheDir):
        jsonData = None
        with open(os.path.join(cacheDir, "repo", "game.json"), "r") as f:
            jsonData = json.load(f)["games"]
        return jsonData

    def _toNames(self, oneGameData):
        ret = {}
        if "zh-Hans" in oneGameData["name"]:
            ret["zh_CN"] = oneGameData["name"]["zh-Hans"]
        if "zh-Hant" in oneGameData["name"]:
            ret["zh_TW"] = oneGameData["name"]["zh-Hant"]
        if "en" in oneGameData["name"]:
            ret["en_US"] = oneGameData["name"]["en"]
        return ret

    def _toFiles(self, oneGameData, cacheDir):
        ret = {}
        ret[GameFileInfo.StandardType.COVER] = {
            GameFileInfo.StandardProperty.NAME: oneGameData["coverFilename"],
            GameFileInfo.StandardProperty.URL: "file://%s/%s/%s" % (os.path.join(cacheDir, "repo", "img"), oneGameData["identifier"], oneGameData["coverFilename"]),
        }
        ret[GameFileInfo.StandardType.MAIN_GAME_DATA] = {
            GameFileInfo.StandardProperty.NAME: "%s.zip" % (oneGameData["identifier"]),
            GameFileInfo.StandardProperty.URL: "mirror://dos-bin/%s.zip" % (oneGameData["identifier"]),
            GameFileInfo.StandardProperty.SIZE: oneGameData["filesize"],
            GameFileInfo.StandardProperty.HASH_SHA256: oneGameData["sha256"],
        }
        return ret
