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


class ElementBase(abc.ABC):

    @abc.abstractmethod
    @property
    def etype(self):
        pass

    @abc.abstractmethod
    @property
    def provider(self):
        pass

    @abc.abstractmethod
    @property
    def name(self):
        pass

    @abc.abstractmethod
    @property
    def parts(self):
        pass


class LocalElementBase(ElementBase):

    @abc.abstractmethod
    @property
    def path(self):
        pass

    @abc.abstractmethod
    def update(self):
        pass


class ElementPartBase(abc.ABC):

    def __init__(self, element, name, is_optional, is_separatable):
        self._element = element

        self._name = name

        self._optional = is_optional

        # part should be separatable, but for some element or some data source, some parts are not separatable
        # even optional part can be un-separatable, this is bad, but this is possible
        self._separatable = is_separatable

    @property
    def name(self):
        return self._name

    @property
    def is_optional(self):
        return self._optional

    @property
    def is_separatable(self):
        return self._separatable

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


class DataSourceBase(abc.ABC):

    PRIORITY_MIN = 0
    PRIORITY_DEFAULT = 5000
    PRIORITY_MAX = 9999

    class CacheParameters:

        def __init__(self, parts):
            self._parts = parts

        @property
        def parts(self):
            return self._parts

    @abc.abstractmethod
    @property
    def name(self):
        pass

    @abc.abstractmethod
    @property
    def description(self):
        pass

    @abc.abstractmethod
    @property
    def homepage(self):
        pass

    @abc.abstractmethod
    @property
    def supported_etypes(self):
        pass

    @abc.abstractmethod
    @property
    def priority(self):
        pass

    @abc.abstractmethod
    def has_element(self, etype, provider, name):
        pass

    @abc.abstractmethod
    def get_element(self, etype, provider, name):
        pass

    @abc.abstractmethod
    def query_elements(self, query):
        pass

    @abc.abstractmethod
    def query_element(self, query):
        pass

    @abc.abstractmethod
    def cache_element(self, element, element_storage, cache_parameters):
        pass


class StorageBase(abc.ABC):

    @abc.abstractmethod
    def query_elements(self, query):
        pass

    @abc.abstractmethod
    def query_element(self, query):
        pass


class LocalStorageBase(StorageBase):

    def __init__(self, path):
        super().__init__()
        self._path = path

    @property
    def path(self):
        return self._path

    def query_elements(self, query):
        ret = []
        for dn in os.listdir(self._path):
            if dn.startswith("."):
                continue
            if not os.path.isdir(os.path.join(self._path, dn)):
                continue
        return ret

    def query_element(self, query):
        pass
