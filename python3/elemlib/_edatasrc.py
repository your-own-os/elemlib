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
from ._ebase import ElementPartBase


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

    @property
    @abc.abstractmethod
    def supported_dir_types(self):
        pass

    @abc.abstractmethod
    def retrieve_sync_data_last_update_time(self, etype):
        pass

    @abc.abstractmethod
    def retrieve_sync_data(self, etype, db_connection):
        pass

    @abc.abstractmethod
    def retrieve_element_part(self, element_id, part_id, dst_dir):
        pass

    @abc.abstractmethod
    def get_cached_element_part(self, elemenet, part_id):
        pass


class CachedElementPart(ElementPartBase):

    def __init__(self, element, part_id):
        super().__init__(element, part_id)

    def is_exclusive_part(self):
        return True

    def is_void_part(self):
        return False

    def get_embed_parts(self):
        return []


# class ElementBackend(ElementBackendBase):

#     def __init__(self, element, syncData):
#         super().__init__(element)
#         self._syncData = syncData

#     def get_description(self):
#         return self._syncData.get("description", "")

#     def get_parts(self):
#         return [self.get_part(x) for x in self._syncData["parts"]]

#     def has_part(self, part_id):
#         return part_id in self._syncData["parts"]

#     @functools.cache
#     def get_part(self, part_id):
#         assert self.has_part(part_id)
#         return ElementPart(self._elem, part_id)

#     def part_is_exclusive_part(self, part_id):
#         return self._syncData["parts"][part_id].get("exclusive", True)

#     def part_is_void_part(self, part_id):
#         return self._syncData["parts"][part_id].get("void", False)

#     def part_get_embed_part_ids(self, part_id):
#         return self._syncData["parts"][part_id].get("embed-parts", [])

#     def get_cached_backend_class(self):
#         return self._syncData.get("backend-class", "_elocal.CachedElementBackendBasic")
