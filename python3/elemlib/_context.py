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


from ._util import Util
from ._estorage import CloudStorage
from ._estorage import LocalSystemStorage
from ._estorage import LocalSystemCachedStorage
from ._estorage import LocalUserCachedStorage
from ._estorage import CacheOption
from ._estorage import LocalStorageBase


class Context:

    def __init__(self, storages, cache_option):
        assert Util.checkTypeOrder(storages, [CloudStorage, LocalSystemStorage, LocalSystemCachedStorage, LocalUserCachedStorage])
        assert isinstance(storages[-1], LocalStorageBase)
        self._storageList = storages

        assert isinstance(cache_option, CacheOption)
        self._cacheOption = cache_option

        self._dataSrcList = []
        # FIXME: create data sources
        for s in storages:
            s._dataSrcList = self._dataSrcList

    def has_element(self, element_id):
        for s in reversed(self._storageList):
            if s.has_element(element_id):
                return True
        return False

    def get_element(self, element_id):
        ret = None
        for s in reversed(self._storageList):
            ret2 = s.get_element(element_id)
            if ret2 is not None:
                if ret is not None:
                    # FIXME
                    assert False
                else:
                    ret = ret2
        return ret

    def get_elements(self, element_wildcards):
        ret = {}
        for s in reversed(self._storageList):
            for id, obj in s.get_elements(element_wildcards).items():
                if id in ret:
                    # FIXME
                    assert False
                else:
                    ret[id] = obj
        ret = list(ret)
        ret.sort()
        return ret

