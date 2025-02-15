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
from retrowh import GameInfo, GameFileInfo
from retrowh import EwProvider, ProviderNotSynchronized, BadProviderContent, GameNotInProvider


class ProviderImpl(EwProvider):

    @property
    def name(self):
        return "ng-wallpaper"

    @property
    def description(self):
        return "National Geography Wallpapers"

    @property
    def homepage(self):
        return "https://github.com/niumoo/bing-wallpaper"

    @property
    def priority(self):
        return self.PRIORITY_DEFAULT

    @property
    def supported_element_types(self):
        return ["wallpaper"]

    @property
    def supported_dir_types(self):
        return [DirType.SYSTEM, DirType.USER]

    @property
    def sync_interval(self):
        return Util.toSeconds("4w")

    def sync(self, common):
        pass

    def is_synced(self):
        pass

    def is_sync_aged(self):
        pass

    def get_last_sync_datetime(self):
        pass

    def get_elements(self, common, element_type, query):
        pass

    def supplement_elements(self, common, element_type, elements):
        pass
