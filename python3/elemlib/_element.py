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
from datetime import datetime
from ._util import Util
from ._handy import Handy
from ._elempart import ElementPart


class Element:

    def __init__(self, library, etype, esource, eindex, elementIdList):
        assert (esource, eindex) == elementIdList[0]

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

    def get_all_part_names(self):
        self._ensurePartDict()
        return self._partDict.keys()

    def get_parts(self, pnames):
        self._ensurePartDict()
        return [self._partDict[x] for x in pnames]

    def is_cache_need_update(self, pnames=None):
        self._ensurePartDict()

        if pnames is None:
            partList = self._partDict.values()
        else:
            partList = [self._partDict[x] for x in pnames]

        for p in partList:
            p._loadDataSrc()
            if p._dataSrc.is_element_part_cache_need_update(self._etype, p._eindex, p._pname):
                return True

        return False

    def cache(self, pnames=None):
        self._ensurePartDict()

        dt = datetime.now()

        if pnames is None:
            partList = self._partDict.values()
        else:
            partList = [self._partDict[x] for x in pnames]

        for p in partList:
            p._loadDataSrc()
            p._dataSrc.cache_element_part(self._etype, p._eindex, p._pname, dt)

    def uncache(self):
        self._ensurePartDict()
        for p in self._partDict.values():
            for esource, eindex in p._elementIdList:
                self._library._dataSrcDict[esource].uncache_element_part(self._etype, eindex, p.pname)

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

    def _getDataSrcAndIndexForPart(self, partObj):
        # data source which do cache takes priority
        for esource, eindex in partObj._elementIdList:
            dataSrc = self._library._dataSrcDict[esource]
            ret = dataSrc.get_element_part_cache_last_update_time(self._etype, eindex, partObj.name)
            if ret is not None:
                return (dataSrc, eindex)

        # simply returns the first
        return (self._library._dataSrcDict[partObj._elementIdList[0][0]], partObj._elementIdList[0][1])
