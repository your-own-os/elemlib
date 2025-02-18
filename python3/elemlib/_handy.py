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
    def checkElementId(element_id):
        # FIXME
        if not isinstance(element_id, str):
            return False
        return True

    @staticmethod
    def splitElementId(element_id):
        return Util.splitToTuple(element_id, "/", 3)

    @staticmethod
    def generateElementId(etype, edatabase, eindex):
        return etype + "/" + edatabase + "/" + eindex

    @staticmethod
    def checkPartId(part_id):
        # FIXME
        if not isinstance(part_id, str):
            return False
        return True

    @staticmethod
    def splitPartId(part_id):
        idx = part_id.rfind("-")
        assert idx >= 0
        return (part_id[:idx], part_id[idx+1:])     # return as part-name, part-version

    @staticmethod
    def generatePartId(pname, pversion):
        return pname + "-" + pversion

    @staticmethod
    def getDataSourceObj(datasrc):
        exec("from .edatasrc.%s import DataSource" % (datasrc))
