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


class Element:

    def __init__(self, etype, edatabase, eindex):
        self._etype = etype
        self._edatabase = edatabase
        self._eindex = eindex
        self._backend = None

    @property
    def id(self):
        return self._etype + "/" + self._edatabase + "/" + self._eindex

    @property
    def etype(self):
        return self._etype

    @property
    def edatabase(self):
        return self._edatabase

    @property
    def eindex(self):
        return self._eindex

    def get_last_update_time(self):
        ret = None
        for p in self.get_parts():
            ptime = self._backend.part_get_last_update_time(p)
            if ret is None or ptime > ret:
                ret = ptime
        return ret

    def get_parts(self):
        return self._backend.get_parts()

    def part_is_optional(self, part):
        return self._backend.part_is_optional(part)

    def part_get_container_part(self, part):
        # part should be separatable, but for some element or some data source, some parts are not separatable
        # even optional part can be un-separatable, this is bad, but this is possible
        return self._backend.part_get_container_part(part)

    def part_get_last_update_time(self, part):
        return self._backend.part_get_last_update_time(part)

    def _attach_backend(self, backend):
        assert backend is not None
        assert self._backend is None
        self._backend = backend


class ElementTypeSpecBase(abc.ABC):

    @abc.abstractmethod
    @staticmethod
    def name():
        pass

    @abc.abstractmethod
    @staticmethod
    def edatabases():
        pass

    @abc.abstractmethod
    @staticmethod
    def std_edatabase_and_eindex(edatabase, eindex):
        pass


class ElementBackendBase(abc.ABC):

    def __init__(self, element):
        self._elem = element

    @abc.abstractmethod
    def get_parts(self):
        pass

    @abc.abstractmethod
    def part_is_optional(self, part):
        pass

    @abc.abstractmethod
    def part_get_container_part(self, part):
        pass

    @abc.abstractmethod
    def part_get_path(self, part):
        pass

    @abc.abstractmethod
    def part_get_last_update_time(self, part):
        pass


class CacheOption:

    def __init__(self, parts):
        self._parts = parts

    @property
    def parts(self):
        return self._parts
