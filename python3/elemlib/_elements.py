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


class ElementsBase(abc.ABC):

    @abc.abstractmethod
    def query(self):
        pass


class CloudElements(ElementsBase):
    pass


class LocalElementsBase(ElementsBase):

    def __init__(self, path):
        self._path = path

    @property
    def path(self):
        return self._path

    def query(self):
        ret = []
        for dn in os.listdir(self._path):
            if dn.startswith("."):
                continue
            if not os.path.isdir(os.path.join(self._path, dn)):
                continue
        return ret

    def get_from(self, elements, etype, provider, name):
        if isinstance(elements, CloudElements):
            assert False
        elif isinstance(elements, LocalElementsBase):
            assert False
        else:
            assert False


class LocalSystemElements(LocalElementsBase):

    def __init__(self):
        super().__init__("/usr/share/elements")


class LocalCachedElements(LocalElementsBase):

    def __init__(self):
        super().__init__("/var/cache/elements")


class LocalUserCachedElements(LocalElementsBase):

    def __init__(self):
        super().__init__(os.path.expanduser("~/.cache/elements"))
