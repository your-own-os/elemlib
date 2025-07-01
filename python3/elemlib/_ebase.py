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
from ._util import Util
from ._handy import Handy


class Element:

    def __init__(self, library, etype, esource, eindex):
        self._library = library
        self._etype = etype
        self._esource = esource
        self._eindex = eindex
        self._partDict = None

    @property
    def etype(self):
        return self._etype

    @property
    def esource(self):
        return self._esource

    @property
    def eindex(self):
        return self._eindex

    def has_part(self, pname, in_cache=False):
        self._loadPartDict()

        p = self._partDict.get(pname, None)
        if p is None:
            return False
        if not in_cache:
            return True

        p._loadBackend()
        if p._backend.is_cached():
            return True
        if not p._backend.is_update_needed():
            # (p.is_cached() is False and p._backend.is_update_needed() is False) means this part is not cachable
            return True
        if p._backend.get_url() is None:                # FIXME
            # this part can be used without caching
            return True
        return False

    def get_part(self, pname, in_cache=False):
        self._loadPartDict()

        p = self._partDict[pname]
        if not in_cache:
            return p

        p._loadBackend()
        assert p._backend.is_cached()
        return p

    def has_parts(self, pnames, cached_only=False):
        self._loadPartDict()

        if not cached_only:
            if "*" in pnames:
                return True
            else:
                return all(x in self._partDict for x in pnames)

        if "*" in pnames:
            partList = self._partDict.values()
        else:
            partList = [self._partDict[x] for x in pnames]
        for p in partList:
            p._loadBackend()
            if p._backend.is_cached():
                continue
            if not p._backend.is_update_needed():
                # (p.is_cached() is False and p._backend.is_update_needed() is False) means this part is not cachable
                continue
            if p._backend.get_url() is None:                # FIXME
                # this part can be used without caching
                continue
            return False
        return True

    def get_parts(self, pnames, cached_only=False):
        self._loadPartDict()
        return [self._partDict[x] for x in pnames]

    def is_update_needed(self, element_usage):
        self._loadPartDict()

        need = element_usage.get(self._etype, self._esource, self._eindex)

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

        need = element_usage.get(self._etype, self._esource, self._eindex)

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
        return os.path.join(d, self._etype, self._esource, self._eindex)

    def _loadPartDict(self):
        if self._partDict is not None:
            return

        c = self._library._dbConnDict[self._etype].cursor()
        c.execute('''
            SELECT p.pname, p.embed_parts
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.from_datasrc = d.name AND p.db = d.db) AND p.esource = ? AND p.eindex = ?
        ''', (self._esource, self._eindex, ))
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
        self._dataSrc = None

    @property
    def pname(self):
        return self._pname

    def is_cached(self):
        self._loadDataSrc()
        return self._dataSrc.is_cached(self)

    def is_usable(self):
        pass

    def _loadDataSrc(self):
        if self._dataSrc is not None:
            return

        c = self._elem._library._dbConnDict[self._elem._etype].cursor()
        c.execute('''
            SELECT DISTINCT p.esource
                FROM tmp.element_part AS p, tmp.datasrc AS d
                WHERE (p.esource = d.name AND p.db = d.db) AND p.esource = ? AND p.eindex = ? AND p.pname = ?
        ''', (self._elem._esource, self._elem._eindex, self._pname))
        ret = c.fetchall()

        if len(ret) == 0:
            self._dataSrc = EmbeddedElementPartBackend()
            return

        # use first datasrc or the first datasrc which is cached
        for row in ret:
            datasrcObj = self._elem._library._dataSrcDict[row["from_datasrc"]]
            backendObj = datasrcObj.get_element_part_backend(self._elem._etype, self._elem._esource, self._elem._eindex, self._pname)
            if self._dataSrc is None:
                self._dataSrc = backendObj
            if backendObj.is_cached(self):
                self._dataSrc = backendObj
                return
        assert self._dataSrc is not None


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
    def get_priority(self, etype):
        pass

    @abc.abstractmethod
    def map_element(self, etype, esource, eindex):
        pass

    @abc.abstractmethod
    def map_element_reverse(self, etype, eindex):
        pass

    @abc.abstractmethod
    def retrieve_sync_data_last_update_time(self, etype):
        pass

    @abc.abstractmethod
    def update_sync_data(self, etype, db_conn):
        pass

    @abc.abstractmethod
    def is_element_part_need_update(self, etype, eindex, pname):
        pass

    @abc.abstractmethod
    def get_element_part_last_cache_time(self, etype, eindex, pname):
        # can return None, means it is not cached
        # this is not cache operation finish time, is batch cache operation start time
        pass

    @abc.abstractmethod
    def get_element_part_url(self, etype, eindex, pname):
        # can return None, means it can only be used locally
        pass

    @abc.abstractmethod
    def cache_element_part(self, etype, eindex, pname, cache_time):
        pass
