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
import fnmatch
import functools
from ._util import Util
from ._handy import Handy


class Element:

    def __init__(self, library, etype, edatabase, eindex):
        self._library = library
        self._etype = etype
        self._edatabase = edatabase
        self._eindex = eindex
        self._partDict = None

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
        self._loadPartDict()
        return self._partDict.values()

    @functools.cache
    def has_part(self, pname):
        self._loadPartDict()
        return pname in self._partDict

    @functools.cache
    def get_part(self, pname):
        self._loadPartDict()
        return self._partDict[pname]

    def is_usable(self, element_usage):
        self._loadPartDict()

        data = element_usage.get(self._etype, self._edatabase, self._eindex)

        def __inOtherParts(pname, parts):
            for p in parts:
                if p.pname == pname:
                    continue
                if pname in p.embed_parts:
                    return True
            return False

        # check languages
        # FIXME
        pass

        # check need_parts
        if "*" in data.need_parts:
            partList = self._partDict.values()
        else:
            partList = [self._partDict[x] for x in data.need_parts]
        for p in partList:
            if not p.is_cached() and p.get_url() is None and not __inOtherParts(p.pname, self._partDict.values()):
                return False

        # check need_cached_parts
        if "*" in data.need_cached_parts:
            # we use partList generated from data.need_parts
            pass
        else:
            partList = [self._partDict[x] for x in data.need_cached_parts]
        for p in partList:
            if not p.is_cached():
                return False

        return True

    def is_update_needed(self, element_usage):
        self._loadPartDict()

        data = element_usage.get(self._etype, self._edatabase, self._eindex)

        if "*" in data.need_cached_parts:
            if "*" in data.need_parts:
                partList = self._partDict.values()
            else:
                partList = [self._partDict[x] for x in data.need_parts]
        else:
            partList = [self._partDict[x] for x in data.need_cached_parts]
        for p in partList:
            if p.is_update_needed():
                return True

        return False

    def update(self, element_usage):
        self._loadPartDict()

        data = element_usage.get(self._etype, self._edatabase, self._eindex)

        if "*" in data.need_cached_parts:
            if "*" in data.need_parts:
                partList = self._partDict.values()
            else:
                partList = [self._partDict[x] for x in data.need_parts]
        else:
            partList = [self._partDict[x] for x in data.need_cached_parts]
        for p in partList:
            if p.is_update_needed():
                p.update()

    def purge(self):
        Util.forceDelete(self.get_local_dir())

    def get_local_dir(self):
        d = Handy.SYSTEM_DIR if self._library._libType else Handy.USER_DIR
        return os.path.join(d, self._etype, self._edatabase, self._eindex)

    def _loadPartDict(self):
        if self._partDict is not None:
            return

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
        self._partDict = [ElementPart(self, x) for x in pset]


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


class ElementUsage:

    class Data:

        def __init__(self):
            self.need_languages = []
            self.need_parts = []
            self.need_cached_parts = []

    def __init__(self):
        self._data = {}

    def add(self, etype, edatabase, eindex, data):
        assert (etype, edatabase, eindex) not in self._data
        assert isinstance(data, ElementUsage.Data)
        if "*" in data.need_languages:
            assert len(data.need_languages) == 1
        if "*" in data.need_parts:
            assert len(data.need_parts) == 1
        if "*" in data.need_cached_parts:
            assert len(data.need_cached_parts) == 1
        if "*" not in data.need_parts:
            assert data.need_cached_parts == ["*"] or Util.listIn(data.need_cached_parts, data.need_parts)
        self._data[(etype, edatabase, eindex)] = data

    def get(self, etype, edatabase, eindex):
        ret = self.Data()

        for k, data in self._data.items():
            et, ed, ei = k
            if etype != et or not fnmatch.fnmatch(edatabase, ed) or not fnmatch.fnmatch(eindex, ei):
                continue

            if "*" in data.languages:
                ret.need_languages = ["*"]
            else:
                for x in data.languages:
                    if x not in ret.need_languages:
                        ret.need_languages.append(x)

            if "*" in data.parts:
                ret.need_parts = ["*"]
            else:
                for x in data.parts:
                    if x not in ret.need_parts:
                        ret.need_parts.append(x)

            if "*" in data.cached_parts:
                ret.need_cached_parts = ["*"]
            else:    
                for x in data.cached_parts:
                    if x not in ret.need_cached_parts:
                        ret.need_cached_parts.append(x)

        return ret

    def __getitem__(self, key):
        if key not in self._data:
            self._data[key] = ElementUsage.Data()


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
    def get_url(self, element_part):
        pass

    @abc.abstractmethod
    def is_cached(self, element_part):
        pass

    @abc.abstractmethod
    def is_update_needed(self, element_part):
        pass

    @abc.abstractmethod
    def update(self, element_part):
        pass
