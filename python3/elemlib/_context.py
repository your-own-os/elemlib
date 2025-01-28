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


from ._data_source import CacheOption
from ._estorage import CloudStorage
from ._estorage import LocalSystemStorage
from ._estorage import LocalSystemCachedStorage
from ._estorage import LocalUserCachedStorage


class Context:

    def __init__(self, storages, cache_option):
        self._storageList = []
        for s in storages:
            self._addStorage(s)

        assert isinstance(cache_option, CacheOption)
        self._cacheOption = cache_option

        self._dataSrcList = []
        for s in storages:
            s._dataSrcList = self._dataSrcList

    def get_elements(self, wildcards):
        ret = set()
        for obj in self._objDict.values():
            ret |= set(obj.list_games())
        ret = list(ret)
        ret.sort()
        return ret

    def get_element(self, element):
        pass

    def clone_or_update_elements(self, wildcards):
        pass

    def clone_or_update_element(self, element):
        pass

    def update_elements(self, wildcards):
        pass

    def update_element(self, element):
        pass

    def _addStorage(self, storage):
        bFound = False
        while isinstance(storage, CloudStorage):
            bFound = True
            if len(self._storageList) == 0:
                break
            assert False
        while isinstance(storage, LocalSystemStorage):
            bFound = True
            if len(self._storageList) == 0:
                break
            if isinstance(self._storageList[-1], CloudStorage):
                break
            assert False
        while isinstance(storage, LocalSystemCachedStorage):
            bFound = True
            if len(self._storageList) == 0:
                break
            if isinstance(self._storageList[-1], CloudStorage):
                break
            if isinstance(self._storageList[-1], LocalSystemStorage):
                break
            assert False
        while isinstance(storage, LocalUserCachedStorage):
            bFound = True
            if len(self._storageList) == 0:
                break
            if isinstance(self._storageList[-1], CloudStorage):
                break
            if isinstance(self._storageList[-1], LocalSystemStorage):
                break
            if isinstance(self._storageList[-1], LocalSystemCachedStorage):
                break
            assert False
        assert bFound

        self._storageList.append(storage)