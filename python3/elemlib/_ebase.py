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
import functools
from ._handy import Handy


class Element:

    def __init__(self, etype, edatabase, eindex, db_connections):
        self._id = Handy.generateElementId(etype, edatabase, eindex)
        self._etype, self._edatabase, self._eindex = etype, edatabase, eindex
        self._dbConnList = db_connections

    @property
    def id(self):
        return self._id

    @property
    def etype(self):
        return self._etype

    @property
    def edatabase(self):
        return self._edatabase

    @property
    def eindex(self):
        return self._eindex

    @property
    @functools.cache
    def description(self):
        return self._backend.get_description()

    def get_parts(self):
        return self._backend.get_parts()

    def has_part(self, part_id):
        return self._backend.has_part(part_id)

    def get_part(self, part_id):
        return self._backend.get_part(part_id)

    def _attach_backend(self, backend):
        assert self._backend is None
        assert backend is not None and backend._elem is self
        self._backend = backend


class ElementPartBase(abc.ABC):

    def __init__(self, element, part_id):
        self._elem = element
        self._id = part_id
        self._pname, self._pversion = Handy.splitPartId(self._id)

    @property
    def id(self):
        return self._id

    @property
    def pname(self):
        return self._pname

    @property
    def pversion(self):
        return self._pversion

    @abc.abstractmethod
    def is_exclusive_part(self):
        pass

    @abc.abstractmethod
    def is_void_part(self):
        pass

    @abc.abstractmethod
    def get_embed_parts(self):
        pass


class CachedElementPartBase(abc.ABC):

    @abc.abstractmethod
    def get_dir(self):
        pass

    @abc.abstractmethod
    def is_update_needed(self):
        pass


class ElementTypeSpecBase(abc.ABC):

    @staticmethod
    @abc.abstractmethod
    def name():
        pass

    @staticmethod
    @abc.abstractmethod
    def edatabases():
        pass

    @staticmethod
    @abc.abstractmethod
    def std_edatabase_and_eindex(edatabase, eindex):
        pass


class ElementBackendBase(abc.ABC):

    def __init__(self, element):
        self._elem = element

    @abc.abstractmethod
    def get_description(self):
        pass

    @abc.abstractmethod
    def get_parts(self):
        pass

    @abc.abstractmethod
    def has_part(self, part_id):
        pass

    @abc.abstractmethod
    def get_part(self, part_id):
        pass

    @abc.abstractmethod
    def part_is_exclusive_part(self, part_id):
        pass

    @abc.abstractmethod
    def part_is_void_part(self, part_id):
        pass

    @abc.abstractmethod
    def part_get_embed_part_ids(self, part_id):
        pass


class CachedElementBackendBase(ElementBackendBase):

    @abc.abstractmethod
    @classmethod
    def init_dir(cls, path, upstream_element):
        pass

    def __init__(self, element, element_dir):
        super().__init__(element)
        self._dir = element_dir

    def get_dir(self):
        self._dir

    @abc.abstractmethod
    def part_get_dir(self, part_id):
        pass

    @abc.abstractmethod
    def part_is_update_needed(self, part_id):
        pass


class CacheOption:

    def __init__(self, parts):
        self._parts = parts

    @property
    def parts(self):
        return self._parts
