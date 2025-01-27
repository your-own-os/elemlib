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


import abc


class ElementBase(abc.ABC):

    @abc.abstractmethod
    @property
    def etype(self):
        pass

    @abc.abstractmethod
    @property
    def provider(self):
        pass

    @abc.abstractmethod
    @property
    def id(self):
        pass

    @abc.abstractmethod
    @property
    def version(self):
        pass

    @abc.abstractmethod
    @property
    def tags(self):
        pass


class LocalElementBase(abc.ABC):

    @abc.abstractmethod
    @property
    def path(self):
        pass

    @abc.abstractmethod
    @property
    def last_update_time(self):
        pass


class StorageBase(abc.ABC):

    def __init__(self):
        self._filters = []

    def add_filter(self, filter):
        self._filter.append(filter)

    @abc.abstractmethod
    def query(self, query):
        pass


class LocalStorageBase(StorageBase):

    def __init__(self, path):
        super().__init__()
        self._path = path

    @property
    def path(self):
        return self._path

    def query(self):
        ret = []
        for dn in os.listdir(self._path):
            if dn.startswith("."):
                continue
            if not os.path.isdir(os.path.join(self._path, dn)):
                continue
        return ret
