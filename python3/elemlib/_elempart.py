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
        assert len(elementIdList) > 0

        self._elem = element
        self._pname = pname
        self._elementIdList = elementIdList

        self._dataSrc = None
        self._eindex = None

    @property
    def pname(self):
        return self._pname

    def get_url(self):
        self._loadDataSrc()
        self._dataSrc.get_element_part_url(self._elem._etype, self._eindex, self._pname)

    def get_local_path(self):
        self._loadDataSrc()
        self._dataSrc.get_element_part_cache_local_path(self._elem._etype, self._eindex, self._pname)

    def get_cache_last_update_time(self):
        self._loadDataSrc()
        self._dataSrc.get_element_part_cache_last_update_time(self._elem._etype, self._eindex, self._pname)

    def _loadDataSrc(self):
        if self._dataSrc is not None:
            return

        # data source which do cache takes priority
        for esource, eindex in self._elementIdList:
            dataSrc = self._elem._library._dataSrcDict[esource]
            ret = dataSrc.get_element_part_cache_last_update_time(self._elem._etype, eindex, self._pname)
            if ret is not None:
                self._dataSrc = dataSrc
                self._eindex = eindex
                return

        # simply use the first
        self._dataSrc = self._elem._library._dataSrcDict[self._elementIdList[0][0]]
        self._eindex = self._elementIdList[0][1]
