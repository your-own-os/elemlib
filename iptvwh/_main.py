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
from ._config import ConfigBase
from ._datasrc import GameNotInDataSource
from ._exception import InstallError, UninstallError
from .etcdir_cfg import Config


class WareHouse:

    def __init__(self, cfg=None):
        if cfg is not None:
            assert isinstance(cfg, ConfigBase)
        else:
            cfg = Config()
        self._cfg = cfg

        self._objDict = {}
        for modname in _getDataSourceModNameList():
            exec("from . import %s" % (modname))
            obj = eval("%s.DataSourceImpl" % (modname))
            self._objDict[obj.name] = obj
        # FIXME: should sort by priority

    @property
    def config(self):
        return self._cfg

    def sync(self):
        for obj in self._objDict:
            obj.sync()

    def list_games(self):
        ret = set()
        for obj in self._objDict.values():
            ret |= set(obj.list_games())
        ret = list(ret)
        ret.sort()
        return ret

    def get_game_metdata(self, platform_name, game_name):
        # FIXME: should merge info
        for obj in self._objDict:
            try:
                return obj.get_game_info(platform_name, game_name)
            except GameNotInDataSource:
                pass
        return None

    def install_game(self, platform_name, game_name, install_mode=0):
        '''
        Install a specific game

        Parameters
        ----------
        game_id: str
            game id
        install_mode: int
            install mode:
            0: install links for game files, info files, auxillary files (as few as possible)
            1: download thumbnail files, install all other files as links
            2: download thumbnail files and game files, install all other files as links
            3: download all files (as more as possible)
        '''

        targetFullfn = os.path.join(self.data_dir, platform_name.value, game_name)

        for obj in self._objDict.values():
            if obj.has_game(platform_name, game_name):
                os.makedirs(targetFullfn, exist_ok=True)
                info = obj.get_game_info(platform_name, game_name)





    def uninstall_game(self, platform_name, game_name):
        fullfn = os.path.join(self.data_dir, platform_name.value, game_name)
        if not os.path.exists(fullfn):
            raise UninstallError("game \"%s\" of platform \"%s\" does not exist" % (game_name, platform_name.value))

    def get_installed_games(self):
        ret = []
        for fn in os.listdir(self._cfg.data_dir):
            fullfn = os.path.join(self._cfg.data_dir, fn)
            for fn2 in os.listdir(fullfn):
                ret.append((fn, fn2))
        return ret

    def update_installed_games(self):
        pass

    def clean_cache(self, pretend=False):
        pass

    def check_config(self, autofix=False, error_callback=None):
        pass

    def check_data(self, autofix=False, error_callback=None):
        pass


def _getDataSourceModNameList(self):
    selfDir = os.path.dirname(os.path.realpath(__file__))
    ret = []
    for fn in os.listdir(os.path.join(selfDir, "datasrc")):
        if os.path.isdir(fn):
            ret.append(fn)
    return ret
