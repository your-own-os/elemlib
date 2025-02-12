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
from ._ebase import ElementBackendBase


class DataSourceBase(abc.ABC):

    PRIORITY_MIN = 0
    PRIORITY_DEFAULT = 5000
    PRIORITY_MAX = 9999

    @property
    @abc.abstractmethod
    def name(self):
        pass

    @property
    @abc.abstractmethod
    def description(self):
        pass

    @property
    @abc.abstractmethod
    def homepage(self):
        pass

    @property
    @abc.abstractmethod
    def priority(self):
        pass

    @property
    @abc.abstractmethod
    def supported_etypes(self):
        pass

    @abc.abstractmethod
    def retrieve_sync_data_last_update_time(self):
        pass

    @abc.abstractmethod
    def retrieve_sync_data(self, etype):
        pass

    @abc.abstractmethod
    def retrieve_element_data(self, element_id, dst_dir, cache_option):
        pass


class ElementBackend(ElementBackendBase):

    def __init__(self, elem, syncInfo):
        super().__init__(elem)
        self._syncInfo = syncInfo

    def get_parts(self):
        return [self.get_part(x) for x in self._syncInfo["parts"]]

    def has_part(self, part_id):
        return part_id in self._syncInfo["parts"]

    @functools.cache
    def get_part(self, part_id):
        assert self.has_part(part_id)
        return ElementPart(self._elem, part_id)

    def part_is_optional(self, part_id):
        assert part._elem is self._elem
        return self._syncInfo["parts"][part_id].get("optional", False)

    def part_get_embed_part_ids(self, part_id):
        assert part._elem is self._elem
        return self._syncInfo["parts"][part_id].get("embed-parts", [])

    def part_is_update_needed(self, part_id):
        assert part._elem is self._elem
        # FIXME
        assert False

    def get_cached_backend_class(self):
        assert part._elem is self._elem
        return self._syncInfo.get("backend-class", "_elocal.CachedElementBackendBasic")
