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
from .._handy import DirType
from .._ebase import CachedElementPartBase
from .._edatasrc import DataSourceBase


class DataSource(DataSourceBase):

    @property
    def name(self):
        return "system"

    @property
    def description(self):
        return "System packages"

    @property
    def homepage(self):
        return ""

    @property
    def priority(self):
        return self.PRIORITY_DEFAULT

    @property
    def supported_etypes(self):
        return ["game-data"]

    @property
    def supported_dir_types(self):
        return [DirType.SYSTEM]

    @property
    def retrieve_sync_data_last_update_time(self):
        ret = datetime.min
        for fullfn in self._pkgsGentoo():
            if os.path.exists(fullfn):
                ret = max(ret, datetime.fromtimestamp(os.stat(fullfn).st_mtime))
        return ret

    def retrieve_sync_data(self, etype, db_connection):
        pass

    def retrieve_element_part(self, element_id, part_id, dst_dir):
        pass

    def get_cached_element_part(self, elemenet, part_id):
        ret = CachedElementPart(elemenet, part_id)

    def _pkgsGentoo(self):
        return {
            # games-action/Raft
            "protondb/648800": [
                "/opt/Raft/***",
            ],
            # games-puzzle/braid-gog, games-puzzle/braid-hb
            "gog/1461061433": [
                "/opt/braid/***",
            ],
            # games-puzzle/brutal-legend-gog
            "gog/1207659253": [
                "/opt/brutal-legend/***",
            ],
            # games-puzzle/world-of-goo-gog, games-puzzle/world-of-goo-hb
            "gog/1421855536": [
                "/opt/world-of-goo/***",
            ],
            # games-fps/doom-data, games-fps/doom-data-gog
            "gog/1440164514": [
                "/usr/share/doom/doom.wad",
                "/usr/share/doom/udoom.wad",
            ],
            # games-fps/doom2-data-gog
            "gog/1435848814": [
                "/usr/share/doom/doom2.wad",
                "/usr/share/doom/master/***",
            ]
        }


class CachedElementPart(CachedElementPartBase):

    def __init__(self, element, part_id, dir):
        super().__init__(element, part_id)
        self._dir = dir

    def is_exclusive_part(self):
        return True

    def is_void_part(self):
        return False

    def get_embed_parts(self):
        return []

    def get_dir(self):
        return self._dir

    def is_update_needed(self):
        return False
