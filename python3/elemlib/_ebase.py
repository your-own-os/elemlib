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
            SELECT DISTINCT p.pname
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ?
        ''', (self._edatabase, self._eindex, ))
        return [ElementPart(self, x["pname"]) for x in c.fetchall()]

    def has_part(self, pname):
        c = self._library._dbConnDict[self._etype].cursor()
        c.execute('''
            SELECT DISTINCT p.pname
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ? AND p.pname = ?
        ''', (self._edatabase, self._eindex, pname, ))
        return c.fetchone() is not None

    @functools.cache
    def get_part(self, pname):
        assert self.has_part(pname)
        return ElementPart(self, pname)

    def is_cached(self, element_usage):
        assert False

    def cache_update(self, element_usage):
        assert False

    def cache_purge(self):
        assert False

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
    def is_void_part(self):
        c = self._elem._library._dbConnDict[self._elem._etype].cursor()
        c.execute('''
            SELECT p.edatabase, p.eindex, p.pname
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ? AND p.pname = ?
        ''', (self._elem._edatabase, self._elem._eindex, self._pname, ))
        return c.fetchone() is None

    @functools.cache
    def get_embed_parts(self):
        c = self._elem._library._dbConnDict[self._elem._etype].cursor()
        c.execute('''
            SELECT p.embed_parts
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ? AND p.pname = ? AND p.from_datasrc = ?
        ''', (self._elem._edatabase, self._elem._eindex, self._pname, self._backend.get_from_datasrc()))
        return c.fetchone()["embed_parts"].split(",")

    def get_url(self, hints=None):
        return self._backend.get_url(hints)

    def get_current_version(self):
        # None means this part is not cached
        return self._backend.get_current_version()

    def is_update_needed(self):
        if self._backend.is_update_needed():
            return True
        if self.get_latest_version() > self.get_current_version():
            return True
        return False

    @functools.cache
    def get_latest_version(self):
        c = self._elem._library._dbConnDict[self._elem._etype].cursor()
        c.execute('''
            SELECT p.version
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND e.edatabase = ? AND e.eindex = ? AND p.pname = ?
        ''', (self._elem._edatabase, self._elem._eindex, self._pname, ))
        return max([x["vesion"] for x in c.fetchall()], key=Handy.compareVerion)

    @functools.cache
    def _fromDatasrcList(self):
        c = self._elem._library._dbConnDict[self._elem._etype].cursor()
        c.execute('''
            SELECT p.from_datasrc
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ? AND p.pname = ?
        ''', (self._elem._edatabase, self._elem._eindex, self._pname, ))
        return [x["from_datasrc"] for x in c.fetchall()]


class ElementUsage:

    def __init__(self):
        self.languages = ["*"]
        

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
    def retrieve_last_update_time(self, etype):
        pass

    @abc.abstractmethod
    def download(self, etype, db_cursor):
        pass


class ElementPartBackendBase(abc.ABC):

    @abc.abstractmethod
    def get_current_version(self, element_part):
        # returns None means this part is not cached be this datasrc
        pass

    @abc.abstractmethod
    def is_update_needed(self, element_part):
        # some times, update is needed even part version is unchanged
        pass

    @abc.abstractmethod
    def download(self, element_part):
        pass
