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
import json
import pathlib


class StorageBase(abc.ABC):

    @abc.abstractmethod
    def has_element(self, etype, edatabase, eindex):
        pass

    @abc.abstractmethod
    def get_element(self, etype, edatabase, eindex):
        pass

    @abc.abstractmethod
    def query_elements(self, query):
        pass

    @abc.abstractmethod
    def query_element(self, query):
        pass


class LocalStorageBase(StorageBase):

    def __init__(self, parent, path):
        super().__init__()
        self._parent = parent
        self._path = path
        self._cacheQueryPath = os.path.join(path, "cache-query.txt")
        self._cacheOptionPath = os.path.join(path, "cache-option.json")

    @property
    def parent(self):
        return self._parent

    @property
    def path(self):
        return self._path

    @property
    def cache_query(self):
        try:
            return pathlib.Path(self._cacheQueryPath).read_text().rstrip("\n")
        except FileNotFoundError:
            return ""

    @property
    def cache_option(self):
        try:
            with open(self._cacheOptionPath, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    def has_element(self, etype, edatabase, eindex):
        pass

    def get_element(self, etype, edatabase, eindex):
        pass

    def query_elements(self, query):
        ret = []
        for dn in os.listdir(self._path):
            if dn.startswith("."):
                continue
            if not os.path.isdir(os.path.join(self._path, dn)):
                continue
        return ret

    def query_element(self, query):
        pass

    def set_cache_query(self, cache_query):
        if not cache_query.endswith("\n"):
            cache_query += "\n"
        pathlib.Path(self._cacheQueryPath).write_text(cache_query)

    def set_cache_option(self, cache_option):
        with open(self._cacheOptionPath, "w") as f:
            json.dump(cache_option, f)


class CloudStorage(StorageBase):

    def query(self, query):
        pass


class LocalSystemStorage(LocalStorageBase):

    def __init__(self):
        super().__init__("/usr/share/elements")


class LocalCachedStorage(LocalStorageBase):

    def __init__(self):
        super().__init__("/var/cache/elements")


class LocalUserCachedStorage(LocalStorageBase):

    def __init__(self):
        super().__init__(os.path.expanduser("~/.cache/elements"))
