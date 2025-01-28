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
from datetime import datetime


class StorageBase(abc.ABC):

    def __init__(self):
        # this variable should be set in Context.__init__()
        self._dataSrcList = None

    @abc.abstractmethod
    def has_element(self, element_id):
        pass

    @abc.abstractmethod
    def get_element(self, element_id):
        pass

    @abc.abstractmethod
    def get_elements(self, element_wildcard):
        pass


class LocalStorageBase(StorageBase):

    def __init__(self, path):
        super().__init__()
        self._path = path
        self._infoPath = os.path.join(self._path, "__info__.json")

    @property
    def path(self):
        return self._path

    def get_last_sync_time(self):
        try:
            with open(self._infoPath, "r") as f:
                info = json.load(f)
                return datetime.strptime(info["last_sync_time"], "%Y-%m-%d %H:%M:%S")
        except FileNotFoundError:
            return None

    @abc.abstractmethod
    def is_sync_needed(self):
        pass

    @abc.abstractmethod
    def sync(self):
        pass

    def has_element(self, element_id):
        assert False

    def get_element(self, element_id):
        assert False

    def get_elements(self, element_wildcard):
        ret = []
        for dn in os.listdir(self._path):
            if dn.startswith("."):
                continue
            if not os.path.isdir(os.path.join(self._path, dn)):
                continue
        return ret


class CloudStorage(StorageBase):

    def has_element(self, element_id):
        assert False

    def get_element(self, element_id):
        assert False

    def get_elements(self, element_wildcard):
        assert False


class LocalSystemStorage(LocalStorageBase):

    def __init__(self):
        super().__init__("/usr/share/elements")


class LocalSystemCachedStorage(LocalStorageBase):

    def __init__(self):
        super().__init__("/var/cache/elements")


class LocalUserCachedStorage(LocalStorageBase):

    def __init__(self):
        super().__init__(os.path.expanduser("~/.cache/elements"))


class CacheOption:

    def __init__(self, parts):
        self._parts = parts

    @property
    def parts(self):
        return self._parts
