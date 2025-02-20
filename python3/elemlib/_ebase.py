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
import enum
import functools
from ._handy import Handy


class Element:

    def __init__(self, parent, etype, edatabase, eindex):
        self._parent = parent
        self._etype = etype
        self._edatabase = edatabase
        self._eindex = eindex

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
                WHERE e.from_datasrc = d.name AND e.db = d.db AND e.edatabase = ? AND e.eindex = ? AND e.description IS NOT NULL
                ORDER BY d.priority DESC
                LIMIT 1
        ''', (self._edatabase, self._eindex, ))
        row = c.fetchone()
        if row:
            return row["description"]
        else:
            return ""

    def get_parts(self):
        assert False

    def has_part(self, pname):
        c = self._parent._dbConnDict[self._etype].cursor()

    @functools.cache
    def get_part(self, pname):
        c = self._parent._dbConnDict[self._etype].cursor()
        c.execute('''
            SELECT p.embed_parts, p.from_datasrc AS datasrc, d.priority
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE p.from_datasrc = d.name AND e.db = d.db AND e.edatabase = ? AND e.eindex = ? AND p.pname = ?
                ORDER BY d.priority DESC
        ''', (self._edatabase, self._eindex, pname, ))

        ret = None
        maxPriority = None
        while True:
            row = c.fetchone()
            ret2 = self._dataSrcDict[row["datasrc"]].get_element_part(self, pname, row["embed_parts"].split(","), maxPriority)
            if ret is not None:
                



            

            row = c.fetchone()



        _dataSrcDict

    def get_local_dir(self):
        if self._parent._libType == self.Type.SYSTEM:
            return os.path.join(Handy.SYSTEM_DIR, self._etype, self._edatabase, self._eindex)
        elif self._parent._libType == self.Type.USER:
            return os.path.join(Handy.USER_DIR, self._etype, self._edatabase, self._eindex)
        else:
            assert False

    def is_cached(self, cache_constrant):
        assert False


class ElementPart(abc.ABC):

    def __init__(self, element, pname):
        self._elem = element
        self._pname = pname

    @property
    def pname(self):
        return self._pname

    @abc.abstractmethod
    def get_current_version(self):
        # None means this part is not cached
        pass

    @abc.abstractmethod
    def get_latest_version(self):
        pass

    @abc.abstractmethod
    def is_void_part(self):
        pass

    @abc.abstractmethod
    def get_embed_parts(self):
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
