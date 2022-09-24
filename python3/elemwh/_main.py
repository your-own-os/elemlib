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
from ...lib._config import ConfigBase
from ...lib.etcdir_cfg import Config


class ElementWareHouse:

    def __init__(self, cfg=None):
        if cfg is not None:
            assert isinstance(cfg, ConfigBase)
        else:
            cfg = Config()
        self._cfg = cfg

        # FIXME
        self._cache = None

    @property
    def config(self):
        return self._cfg

    @property
    def cache(self):
        return self._cache

    def get_element(self, element_type, query):
        pass

    def query_elements(self, element_type, query):
        ret = set()
        for obj in self._objDict.values():
            ret |= set(obj.list_games())
        ret = list(ret)
        ret.sort()
        return ret

    def permit(self, element_type, wildcard):
        pass
