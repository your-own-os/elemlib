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
import functools
from ._util import Util
from ._handy import Handy


class Element:

    def __init__(self, library, etype, edatabase, eindex):
        self._library = library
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

    def get_parts(self):
        c = self._library._dbConnDict[self._etype].cursor()
        c.execute('''
            SELECT p.pname, p.embed_parts
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ?
        ''', (self._edatabase, self._eindex, ))
        pset = set()
        row = c.fetchone()
        while row is not None:
            pset.add(row["pname"])
            for x in row["embed_parts"].split(","):
                pset.add(x)
            row = c.fetchone()
        return [ElementPart(self, x) for x in pset]

    def has_part(self, pname):
        c = self._library._dbConnDict[self._etype].cursor()
        c.execute('''
            SELECT DISTINCT p.pname, p.embed_parts
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ? AND p.pname = ?
        ''', (self._edatabase, self._eindex, pname, ))
        row = c.fetchone()
        while row is not None:
            if row["pname"] == pname:
                return True
            if pname in row["embed_parts"].split(","):
                return True
            row = c.fetchone()
        return False

    @functools.cache
    def get_part(self, pname):
        assert self.has_part(pname)
        return ElementPart(self, pname)

    def is_usable(self, element_usage):
        assert False

    def is_update_needed(self, element_usage):
        assert False

    def update(self, element_usage):
        assert False

    def purge(self):
        Util.forceDelete(self.get_local_dir())

    def get_local_dir(self):
        d = Handy.SYSTEM_DIR if self._library._libType else Handy.USER_DIR
        return os.path.join(d, self._etype, self._edatabase, self._eindex)


class ElementPart:

    def __init__(self, element, pname):
        self._elem = element
        self._pname = pname
        self._backend = None        # self._backend is None for void part

    @property
    def pname(self):
        return self._pname

    @functools.cache
    def get_embed_parts(self):
        c = self._elem._library._dbConnDict[self._elem._etype].cursor()
        c.execute('''
            SELECT p.embed_parts
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ? AND p.pname = ? AND p.from_datasrc = ?
        ''', (self._elem._edatabase, self._elem._eindex, self._pname, self._backend.get_from_datasrc(self)))
        return c.fetchone()["embed_parts"].split(",")

    def get_url(self):
        return self._backend.get_url(self)

    def is_usable(self, element_usage):
        return self._backend.is_usable(self, element_usage)

    def is_update_needed(self, element_usage):
        return self._backend.is_update_needed(self, element_usage)


class ElementUsage:

    def __init__(self):
        self.languages = ["*"]
        self.download_parts = ["*"]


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


class DataSourceBase(abc.ABC):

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
    def supported_etypes(self):
        pass

    @property
    @abc.abstractmethod
    def supported_dir_types(self):
        pass

    @abc.abstractmethod
    def get_sync_data_backend(self, etype):
        pass

    @abc.abstractmethod
    def get_element_part_backend(self, etype, edatabase, eindex, pname):
        pass


class SyncDataBackendBase(abc.ABC):

    @abc.abstractmethod
    @property
    def from_datasrc(self):
        pass

    @abc.abstractmethod
    def retrieve_last_update_time(self, etype):
        pass

    @abc.abstractmethod
    def update(self, etype, db_cursor):
        pass


class ElementPartBackendBase(abc.ABC):

    @abc.abstractmethod
    @property
    def from_datasrc(self):
        pass

    @abc.abstractmethod
    def match(self, element_part):
        pass

    @abc.abstractmethod
    def get_url(self, element_part):
        pass

    @abc.abstractmethod
    def is_usable(self, element_part, element_usage):
        pass

    @abc.abstractmethod
    def is_update_needed(self, element_part, element_usage):
        pass

    @abc.abstractmethod
    def update(self, element_part, element_usage):
        pass
