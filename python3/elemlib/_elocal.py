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
import glob
import json
from datetime import datetime
from ._util import Util
from ._handy import Handy
from ._ebase import ElementBackendBase


class Context:

    # Context() should be singleton
    _context = None

    class PriviledgeLevel(enum.Enum):
        SYSTEM = enum.auto()
        SYSTEM_CACHE = enum.auto()
        USER_CACHE = enum.auto()

    def __init__(self, privilege_level):
        assert self._context is None
        assert isinstance(privilege_level, self.PriviledgeLevel)

        systemDir = "/usr/share/elements"
        systemCacheDir = "/var/cache/elements"
        userCacheDir = os.path.expanduser("~/.cache/elements")

        if privilege_level == self.PriviledgeLevel.SYSTEM:
            self._paths = [systemDir]
            if not os.path.exists(systemDir):
                os.makedirs(systemDir)
                # FIXME: should ensure mode
        elif privilege_level == self.PriviledgeLevel.SYSTEM_CACHE:
            self._paths = [systemDir, systemCacheDir]
            if not os.path.exists(systemCacheDir):
                os.makedirs(systemCacheDir)
                # FIXME: should ensure mode
                # FIXME: should ensure owner/group to elemlib/elemlib
        elif privilege_level == self.PriviledgeLevel.USER_CACHE:
            self._paths = [systemDir, systemCacheDir, userCacheDir]
            if not os.path.exists(userCacheDir):
                os.makedirs(userCacheDir)
                # FIXME: should ensure mode
        else:
            assert False

        self._dataSrcList = []
        # FIXME: init this list

        self._lastSyncTime = {}
        self._syncInfo = {}

        # clear my directory
        fullfn = os.path.join(self._paths[-1], etype)
        for edatabase in os.listdir(fullfn):
            fullfn = os.path.join(fullfn, edatabase)
            for eindex in os.listdir(fullfn):
                fullfn = os.path.join(fullfn, eindex)
                for fullfn in glob.glob(os.path.join(fullfn, "part-*")):
                    pass

        self._context = self

    def dispose(self):
        assert self._context is self
        self._context = None

    @property
    def all_etypes(self):
        return []

    def get_last_sync_time(self, etype):
        if etype not in self._lastSyncTime:
            infoFile = os.path.join(self._paths[-1], etype, "__sync_time__.json")
            try:
                with open(infoFile, "r") as f:
                    data = json.load(f)
                    self._lastSyncTime[etype] = datetime.strptime(data["data"], "%Y-%m-%d %H:%M:%S")
            except FileNotFoundError:
                self._lastSyncTime[etype] = None
        return self._lastSyncTime[etype]

    def is_sync_needed(self, etype):
        pass

    def sync(self, etype):
        pass

    def get_element(self, element_id):
        assert False

    def get_elements(self, element_wildcard):
        assert Handy.checkElementWildcard(element_wildcard)

        ret = []
        for dn in os.listdir(self._path):
            if not os.path.isdir(os.path.join(self._path, dn)):
                continue
        return ret

    def get_cached_element(self, element_id, cache_option=None):
        assert False

    def get_cached_elements(self, element_wildcard, cache_option=None):
        assert False

    def is_element_cached(self, element_id, cache_option=None):
        assert False

    def cache_element(self, element_id, cacheOption):
        pass

    def remove_cached_element(self, element_id):
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.dispose()


class CachedElementDefaultBackend(ElementBackendBase):

    def __init__(self, element, element_path):
        super().__init__(element)
        self._path = element_path

    @property
    def path(self):
        return self._path

    def update(self):
        assert False

    def get_parts(self):
        return os.listdir(self._path)

    def part_is_optional(self, part):
        assert False

    def part_get_container_part(self, part):
        assert False

    def part_get_last_update_time(self, part):
        assert False

    def part_get_path(self, part):
        return os.path.join(self._path, "part-%s" % (part))

    def part_update(self, part):
        assert False

    def part_remove(self, part):
        assert self._elem.part_is_optional(part)
        assert self._elem.part_get_container_part(part) is None
        Util.forceDelete(self.part_get_path(part))
