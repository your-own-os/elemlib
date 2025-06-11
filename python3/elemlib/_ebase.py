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

        need = element_usage.get(self._etype, self._edatabase, self._eindex)

        # check languages
        # FIXME
        pass

        # check parts and cached_parts
        if "*" in need.parts:
            partList = self._partDict.values()
        else:
            partList = [self._partDict[x] for x in need.parts]
        for p in partList:
            p._loadBackend()
            if p._backend.is_cached():
                continue
            if not p._backend.is_update_needed():
                # (p.is_cached() is False and p._backend.is_update_needed() is False) means this part is not cachable
                continue
            if not ("*" in need.cached_parts or p.pname in need.cached_parts):
                if p._backend.get_url() is not None:
                    # this part can be used without caching
                    continue
            return False

        return True

    def is_update_needed(self, element_usage):
        self._loadPartDict()

        need = element_usage.get(self._etype, self._edatabase, self._eindex)

        if "*" in need.cached_parts:
            if "*" in need.parts:
                partList = self._partDict.values()
            else:
                partList = [self._partDict[x] for x in need.parts]
        else:
            partList = [self._partDict[x] for x in need.cached_parts]
        for p in partList:
            p._loadBackend()
            if p._backend.is_update_needed():
                return True

        return False

    def update(self, element_usage):
        self._loadPartDict()

        need = element_usage.get(self._etype, self._edatabase, self._eindex)

        if "*" in need.cached_parts:
            if "*" in need.parts:
                partList = self._partDict.values()
            else:
                partList = [self._partDict[x] for x in need.parts]
        else:
            partList = [self._partDict[x] for x in need.cached_parts]
        for p in partList:
            p._loadBackend()
            if p._backend.is_update_needed():
                p._backend.update()

    def purge(self):
        for p in self._partDict.values():
            p._backend = None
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
        self._backend = None

    @property
    def pname(self):
        return self._pname

    @functools.cache
    def get_embed_parts(self):
        self._loadBackend()

        if isinstance(self._backend, EmbeddedElementPartBackend):
            # embedded part has no embed parts
            return []

        c = self._elem._library._dbConnDict[self._elem._etype].cursor()
        c.execute('''
            SELECT p.embed_parts
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ? AND p.pname = ? AND p.from_datasrc = ?
        ''', (self._elem._edatabase, self._elem._eindex, self._pname, self._backend.from_datasrc))
        return c.fetchone()["embed_parts"].split(",")

    def get_url(self):
        self._loadBackend()
        return self._backend.get_url(self)

    def is_cached(self):
        self._loadBackend()
        return self._backend.is_cached(self)

    def _loadBackend(self):
        if self._backend is not None:
            return

        c = self._elem._library._dbConnDict[self._elem._etype].cursor()
        c.execute('''
            SELECT DISTINCT p.from_datasrc
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.edatabase = ? AND p.eindex = ? AND p.pname = ?
        ''', (self._elem._edatabase, self._elem._eindex, self._pname))
        ret = c.fetchall()

        if len(ret) == 0:
            self._backend = EmbeddedElementPartBackend()
            return

        # use first datasrc or the first datasrc which is cached
        for row in ret:
            datasrcObj = self._elem._library._dataSrcDict[row["from_datasrc"]]
            backendObj = datasrcObj.get_element_part_backend(self._elem._etype, self._elem._edatabase, self._elem._eindex, self._pname)
            if self._backend is None:
                self._backend = backendObj
            if backendObj.is_cached(self):
                self._backend = backendObj
                return
        assert self._backend is not None


class ElementUsage:

    class Need:

        def __init__(self):
            self.languages = []
            self.parts = []
            self.cached_parts = []

    def __init__(self):
        self._data = {}

    def add(self, etype, edatabase, eindex, data):
        assert (etype, edatabase, eindex) not in self._data
        assert isinstance(data, ElementUsage.Need)
        if "*" in data.languages:
            assert len(data.languages) == 1
        if "*" in data.parts:
            assert len(data.parts) == 1
        if "*" in data.cached_parts:
            assert len(data.cached_parts) == 1
        if "*" not in data.parts:
            assert data.cached_parts == ["*"] or Util.listIn(data.cached_parts, data.parts)
        self._data[(etype, edatabase, eindex)] = data

    def get(self, etype, edatabase, eindex):
        ret = self.Need()

        for k, data in self._data.items():
            et, ed, ei = k
            if etype != et or not fnmatch.fnmatch(edatabase, ed) or not fnmatch.fnmatch(eindex, ei):
                continue

            if "*" in data.languages:
                ret.languages = ["*"]
            else:
                for x in data.languages:
                    if x not in ret.languages:
                        ret.languages.append(x)

            if "*" in data.parts:
                ret.parts = ["*"]
            else:
                for x in data.parts:
                    if x not in ret.parts:
                        ret.parts.append(x)

            if "*" in data.cached_parts:
                ret.cached_parts = ["*"]
            else:    
                for x in data.cached_parts:
                    if x not in ret.cached_parts:
                        ret.cached_parts.append(x)

        return ret

    def __getitem__(self, key):
        if key not in self._data:
            self._data[key] = ElementUsage.Need()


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

    @property
    @abc.abstractmethod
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


class EmbeddedElementPartBackend(ElementPartBackendBase):

    @property
    def from_datasrc(self):
        assert False

    def get_url(self, element_part):
        return None

    def is_cached(self, element_part):
        return False

    def is_update_needed(self, element_part):
        return False

    def update(self, element_part):
        assert False
