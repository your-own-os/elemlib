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

    def __init__(self, parent, etype, edatabase, eindex):
        self._parent = parent
        self._id = Handy.generateElementId(etype, edatabase, eindex)
        self._etype, self._edatabase, self._eindex = etype, edatabase, eindex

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
        c = self._parent._dbConnDict[self._etype].cursor()
        c.execute('''
            SELECT description
                FROM tmp.element AS e, tmp.datasrc AS d
                WHERE e.from_datasrc = d.name AND e.db = d.db AND e.edatabase = ? AND e.eindex = ?
                    AND (d.name, d.db, d.last_update_time) IN tmp.t_valid_datasrc
                ORDER BY d.priority DESC
        ''', (self._edatabase, self._eindex, ))

        row = c.fetchone()
        retRow = row
        while row:
            if self._parent._dataSrcDict[retRow['datasrc']].priority < self._parent._dataSrcDict[row['datasrc']].priority:
                retRow = row

        if retRow["description"] is not None:
            return retRow["description"]
        else:
            return ""

    def get_parts(self):
        return self._backend.get_parts()

    def has_part(self, part_id):
        return self._backend.has_part(part_id)

    def get_part(self, part_id):
        return self._backend.get_part(part_id)


class ElementPartBase(abc.ABC):

    class CacheStatus(enum.Enum):
        NOT_USABLE = enum.auto()        # part content is not cached at all
        NEED_UPDATE = enum.auto()       # the cached part content is not the newest
        GOOD = enum.auto()              # part is cached, but is not from the data source with the highest priority
        PERFECT = enum.auto()           # part is cached from the data source with the highest priority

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

    @abc.abstractmethod
    def get_cache_status(self):
        pass

    @abc.abstractmethod
    def get_dir(self):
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


class CacheConstraint:

    def __init__(self, parts):
        self._parts = parts

    @property
    def needed_parts(self):
        return self._parts
