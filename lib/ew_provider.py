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


import abc
import enum


class EwProvider:

    DEFAULT_PRIORITY = 5000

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
    def priority(self):
        pass

    @abc.abstractmethod
    @property
    def supported_element_types(self):
        pass

    @abc.abstractmethod
    def sync(self, common):
        pass

    @abc.abstractmethod
    def is_synced(self):
        pass

    @abc.abstractmethod
    def is_sync_aged(self):
        pass

    @abc.abstractmethod
    def get_last_sync_datetime(self):
        pass

    @abc.abstractmethod
    def query_elements(self, common, element_type, query):
        pass

    @abc.abstractmethod
    def supplement_elements(self, common, element_type, elements):
        pass


class EwProviderCommonParameters:

    def __init__(self):
        self.cache_dir = None


class EwProviderError(Exception):
    pass


class EwProviderNotSynchronized(EwProviderError):

    def __init__(self, provider):
        self.provider = provider
        super().__init__("provider \"%s\" not synchronized" % (self.provider.name))


class EwBadProviderData(EwProviderError):

    def __init__(self, provider, msg):
        self.provider = provider
        super().__init__(msg)


class EwElementNotInProvider(EwProviderError):

    def __init__(self, provider, element):
        self.provider = provider
        self.element = element
        super().__init__("provider \"%s\" has no %r" % (self.provider.name, self.element))
