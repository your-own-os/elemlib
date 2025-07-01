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
import itertools
from ._util import Util
from ._handy import Handy
from ._elempart import ElementPart


class Element:

    def __init__(self, library, etype, esource, eindex, elementIdList):
        self._library = library
        self._etype = etype
        self._esource = esource
        self._eindex = eindex
        self._elementIdList = elementIdList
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
        self._ensurePartDict()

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
        self._ensurePartDict()

        p = self._partDict[pname]
        if not in_cache:
            return p

        p._loadBackend()
        assert p._backend.is_cached()
        return p

    def has_parts(self, pnames, in_cache=False):
        self._ensurePartDict()

        if not in_cache:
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

    def get_parts(self, pnames, in_cache=False):
        self._ensurePartDict()
        return [self._partDict[x] for x in pnames]

    def is_update_needed(self, element_usage):
        self._ensurePartDict()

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
        self._ensurePartDict()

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
        self._ensurePartDict()
        for p in self._partDict.values():
            for esource, eindex in p._elementIdList:
                self._library._dataSrcDict[esource].purge_element_part(self._etype, esource, eindex, p.pname)

    def _ensurePartDict(self):
        if self._partDict is not None:
            return

        self._partDict = {}
        try:
            c = self._library._dbConnDict[self._etype].execute('''
                SELECT DISTINCT p.esource, p.eindex, p.pname
                    FROM tmp.element_part AS p, tmp.datasrc AS d
                    WHERE (p.esource = d.name AND p.db = d.db) AND (%s)
            ''' % (" OR ".join("(p.esource = ? AND p.eindex = ?)" * len(self._elementIdList))), itertools.chain(self._elementIdList))
            row = c.fetchone()
            while row is not None:
                self._partDict.setdefault(row["pname"], set()).add((row["esource"], row["eindex"]))
                row = c.fetchone()

            for pname, elemIdSet in self._partDict.items():
                self._partDict[pname] = ElementPart(self, pname, elemIdSet)
        except BaseException:
            self._partDict = None
            raise
