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


from ._config import ConfigBase


class Config(ConfigBase):

    DEFAULT_CONFIG_DIR = "/etc/iptvwh"

    DEFAULT_DATA_DIR = "/var/lib/iptvwh"

    DEFAULT_CACHE_DIR = "/var/cache/iptvwh"

    DEFAULT_TMP_DIR = "/var/tmp/iptvwh"

    def __init__(self, cfgdir=DEFAULT_CONFIG_DIR):
        self._cfgDir = cfgdir
        self._dataDir = self.DEFAULT_DATA_DIR
        self._cacheDir = self.DEFAULT_CACHE_DIR
        self._tmpDir = self.DEFAULT_TMP_DIR

    @property
    def cfg_dir(self):
        return self._cfgDir

    @property
    def data_dir(self):
        return self._dataDir

    @property
    def cache_dir(self):
        return self._cacheDir

    @property
    def tmp_dir(self):
        return self._tmpDir
