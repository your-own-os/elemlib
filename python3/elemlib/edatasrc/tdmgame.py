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
from .._edatasrc import DataSourceBase


class DataSource(DataSourceBase):

    # some PSP games
    # https://bbs.3dmgame.com/thread-6562469-1-1.html
    # https://pan.baidu.com/s/1MGMDViVZcrcJNqoKc3Z4tw?pwd=6666#list/path=%2F

    @property
    def name(self):
        return "tdmgame"

    @property
    def description(self):
        return "3DMGame"

    @property
    def homepage(self):
        return "https://www.3dmgame.com"

    @property
    def priority(self):
        return self.PRIORITY_DEFAULT

    @property
    def supported_etypes(self):
        return ["game-data"]

    @property
    def supported_dir_types(self):
        return [DirType.SYSTEM, DirType.USER]

    @property
    def sync_interval(self):
        return Util.toSeconds("4w")

    @property
    def retrieve_sync_data_last_update_time(self):
        assert False

    def retrieve_sync_data(self, etype):
        pass

    def retrieve_element_part(self, element_id, part_id, dst_dir):
        pass
