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


class Element:

    class Part:

        def __init__(self):
            self._name = None
            self._optional = None
            self._containingPart = None
            self._lastUpdateTime = None

        @property
        def name(self):
            assert self._name is not None
            return self._name

        @property
        def is_optional(self):
            assert self._optional is not None
            return self._optional

        def get_containing_part(self):
            # part should be separatable, but for some element or some data source, some parts are not separatable
            # even optional part can be un-separatable, this is bad, but this is possible
            assert self._containingPart is not None
            return self._containingPart

        def get_part_last_update_time(self):
            assert self._lastUpdateTime is not None
            return self._lastUpdateTime

    def __init__(self, etype, edatabase, eindex):
        self._etype = etype
        self._edatabase = edatabase
        self._eindex = eindex
        self._parts = []

    @property
    def id(self):
        return self._etype + "/" + self._edatabase + "/" + self._eindex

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
    def parts(self):
        return self._parts

    def get_last_update_time(self):
        ret = None
        for p in self._parts:
            ptime = p.get_last_update_time()
            if ret is None or ptime > ret:
                ret = ptime
        return ret


class LocalElementBase(ElementBase):

    @abc.abstractmethod
    @property
    def path(self):
        pass

    @abc.abstractmethod
    def update(self):
        pass


class ElementPartBase(abc.ABC):

    def __init__(self, element, name, is_optional):
        self._element = element

        self._name = name

        self._optional = is_optional

    @property
    def name(self):
        return self._name

    @property
    def is_optional(self):
        return self._optional

    @property
    def embedded_in(self):
        # part should be separatable, but for some element or some data source, some parts are not separatable
        # even optional part can be un-separatable, this is bad, but this is possible
        pass

    @abc.abstractmethod
    @property
    def last_update_time(self):
        pass


class LocalElementPartBase(ElementPartBase):

    def __init__(self, element, name, is_optional, is_separatable):
        assert isinstance(element, LocalElementBase)
        super().__init__(element, name, is_optional, is_separatable)

    def remove(self):
        assert self.is_optional and self.is_separatable
        fullfn = os.path.join(self._element.path, "part-%s" % (self.name))
        Util.forceDelete(fullfn)
