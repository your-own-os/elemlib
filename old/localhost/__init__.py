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
import abc
from datetime import datetime
from iptvwh import GameInfo
from iptvwh import DataSource


class RepoImpl(DataSource):

    @property
    def name(self):
        return "localhost"

    @property
    def priority(self):
        return self.DEFAULT_PRIORITY

    @property
    def last_sync_datetime(self):
        return datetime.min

    def sync(self, cacheDir):
        # do nothing
        return

    def list_games(self):
        ret = []
        for g in _supported_game_ids:
            fullfn = os.path.join("/opt", os.path.basename(g))
            if os.path.exists(fullfn):
                ret.append(g)
        return ret

    @abc.abstractmethod
    def get_game_info(self, game_platform, game_name):
        ret = GameInfo()
        ret._runner = "wine"
        return ret



_supported_game_ids = [
    "pc/need-for-speed9",
]
