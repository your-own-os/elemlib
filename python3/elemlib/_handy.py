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
import enum
from ._util import Util


class RunningEnvironmentError(Exception):
    pass


class ConfigError(Exception):
    pass


class SyncError(Exception):
    pass


class FetchError(Exception):
    pass


class InvalidCachedElement(Exception):
    pass


class DataError(Exception):
    pass


class DirType(enum.Enum):
    SYSTEM = enum.auto()
    USER = enum.auto()
    SYSTEM_CUSTOM = enum.auto()
    USER_CUSTOM = enum.auto()

    @staticmethod
    def getDirPath(dir_type):
        if dir_type == DirType.SYSTEM:
            return "/usr/share/elements"
        elif dir_type == DirType.USER:
            return os.path.expanduser("~/.cache/elements")
        elif dir_type == DirType.SYSTEM_CUSTOM:
            # there's no standard directory for this
            assert False
        elif dir_type == DirType.USER_CUSTOM:
            # there's no standard directory for this
            assert False
        else:
            assert False


class Handy:

    @staticmethod
    def getAllElementTypes():
        # we don't publish this function to user
        # user should only use element type(s) he is interested in
        # user must know the element types he uses and know the meaning of each of them
        selfDir = os.path.dirname(os.path.realpath(__file__))
        ret = []
        for fn in os.listdir(os.path.join(selfDir, "etype")):
            if fn == "__init__.py":
                continue
            if not fn.endswith(".py"):
                continue
            ret.append(fn[:-3].replace("_", "-"))
        return ret

    @staticmethod
    def getDataSourceObj(datasrc):
        exec("from .edatasrc.%s import DataSource" % (datasrc))
