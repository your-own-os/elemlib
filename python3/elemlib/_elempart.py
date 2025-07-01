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


class ElementPart:

    def __init__(self, element, pname, elementIdList):
        self._elem = element
        self._pname = pname
        self._elementIdList = elementIdList
        self._dataSrc = None

    @property
    def pname(self):
        return self._pname

    def get_last_cache_time(self):
        self._loadDataSrc()
        return self._dataSrc.is_cached(self)

    def get_local_path(self):
        pass

    def get_url(self):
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
