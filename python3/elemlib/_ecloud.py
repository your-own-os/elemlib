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

    @abc.abstractmethod
    @property
    def name(self):
        pass

    @abc.abstractmethod
    @property
    def description(self):
        pass

    @abc.abstractmethod
    @property
    def homepage(self):
        pass

    @abc.abstractmethod
    @property
    def priority(self):
        pass

    @abc.abstractmethod
    @property
    def supported_etypes(self):
        pass

    @abc.abstractmethod
    def get_last_update_time(self):
        pass

    @abc.abstractmethod
    def has_element(self, element_id):
        pass

    @abc.abstractmethod
    def get_sync_info_for_element(self, element_id):
        pass

    @abc.abstractmethod
    def get_sync_info_for_elements(self, element_wildcard):
        pass

    @abc.abstractmethod
    def retrieve_element_files(self, element_id, dst_dir, part=None):
        pass


class ElementBackend(ElementBackendBase):

    def __init__(self, element, syncInfo):
        super().__init__(element)
        self._syncInfo = syncInfo

    def get_parts(self):
        return list(self._syncInfo["parts"].keys())

    def part_is_optional(self, part):
        return self._syncInfo["parts"][part].get("optional", False)

    def part_get_container_part(self, part):
        return self._syncInfo["parts"][part].get("container-part", None)

    def part_get_last_update_time(self, part):
        return self._syncInfo["parts"][part]["last-update-time"]

    def get_cached_backend_class(self):
        if len(self.get_parts()) == 0:
            return self._syncInfo.get("backend-class", "_elocal.CachedElementBackendBasic")
        else:
            return self._syncInfo.get("backend-class", "_elocal.CachedElementBackendWithParts")
