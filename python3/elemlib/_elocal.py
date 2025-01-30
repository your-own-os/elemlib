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
import pathlib
import fnmatch
import functools
from datetime import datetime
from ._util import Util
from ._handy import Handy
from ._ebase import Element, ElementBackendBase
from ._ecloud import ElementBackend


class Library:

    class PriviledgeLevel(enum.Enum):
        SYSTEM = enum.auto()
        SYSTEM_CACHE = enum.auto()
        USER_CACHE = enum.auto()

    def __init__(self, privilege_level):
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

        # clear old sync info in my directory
        for etype in self.all_etypes:
            syncTimeFile = os.path.join(self._paths[-1], etype, ".sync-time")
            syncInfoFile = os.path.join(self._paths[-1], etype, ".sync-info")
            if os.path.exists(syncTimeFile):
                lastSyncTime = datetime.strptime(pathlib.Path(syncTimeFile).read_text(), "%Y-%m-%d %H:%M:%S")
                for p in self._paths[:-1]:
                    syncTimeFile2 = os.path.join(p, etype, ".sync-time")
                    if os.path.exists(syncTimeFile2):
                        lastSyncTime2 = datetime.strptime(pathlib.Path(syncTimeFile2).read_text(), "%Y-%m-%d %H:%M:%S")
                        if lastSyncTime2 >= lastSyncTime:
                            Util.forceDelete(syncInfoFile)
                            Util.forceDelete(syncTimeFile)
                            break
            else:
                Util.forceDelete(syncInfoFile)

    def dispose(self):
        del self._syncInfo
        del self._lastSyncTime
        del self._dataSrcList
        del self._paths

    @functools.cached
    @property
    def all_etypes(self):
        selfDir = os.path.dirname(os.path.realpath(__file__))
        ret = []
        for fn in os.listdir(os.path.join(selfDir, "etype")):
            if fn == "__init__.py":
                continue
            if not fn.endswith(".py"):
                continue
            ret.append(fn[:-3].replace("_", "-"))
        return ret

    def get_last_sync_time(self, etype):
        self._loadLastSyncTime(etype)
        return self._lastSyncTime[etype]

    def is_sync_needed(self, etype):
        pass

    def sync(self, etype):


        self._saveLastSyncTime()

    def get_element(self, element_id):
        etype, edatabase, eindex = Handy.splitElementWildcardOrId(element_id)
        self._loadSyncInfo(etype)

        ret = Element(etype, edatabase, eindex)
        ret._attach_backend(ElementBackend(ret, self._syncInfo[etype][(edatabase, eindex)]))
        return ret

    def get_elements(self, element_wildcard):
        etype, edatabase, eindex = Handy.splitElementWildcardOrId(element_wildcard)
        self._loadSyncInfo(etype)

        ret = []
        for et in self.all_etypes:
            if not fnmatch.fnmatch(et, etype):
                continue
            for k, syncInfo in self._syncInfo[et].items():
                if not fnmatch.fnmatch(k[0], edatabase) or not fnmatch.fnmatch(k[1], eindex):
                    continue
                e = Element(et, k[0], k[1])
                e._attach_backend(ElementBackend(e, syncInfo))
                ret.append(e)
        return ret

    def get_cached_element(self, element_id, cache_option=None):
        etype, edatabase, eindex = Handy.splitElementWildcardOrId(element_id)
        fullfn = os.path.join(self._paths[-1], etype, edatabase, eindex)
        if not os.path.exists(fullfn):
            return None

        ret = Element(etype, edatabase, eindex)
        ret._attach_backend(CachedElementDefaultBackend(ret, fullfn))
        # FIXME: check if the element complies with cache_option

        return ret

    def get_cached_elements(self, element_wildcard, cache_option=None):
        ret = []
        for fullfn in glob.glob(Util.forceDelete(os.path.join(self._paths[-1], element_wildcard))):
            element_id = fullfn.replace(self._paths[-1] + "/", "")
            e = Element(*Handy.splitElementWildcardOrId(element_id))
            e._attach_backend(ElementBackend(e, fullfn))
            ret.append(e)
        return ret

    def cache_element(self, element_id, cacheOption):
        pass

    def remove_cached_element(self, element_id):
        # remove element directory
        fullfn = os.path.join(self._path[-1], element_id)
        Util.forceDelete(fullfn)

        # remove edatabase directory if neccessary
        fullfn = os.path.dirname(fullfn)
        Util.removeEmptyDir(fullfn)

        # don't remove etype directory
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.dispose()

    def _loadLastSyncTime(self, etype):
        if etype not in self._lastSyncTime:
            try:
                syncTimeFile = os.path.join(self._paths[-1], etype, ".sync-time")
                buf = pathlib.Path(syncTimeFile).read_text()
                self._lastSyncTime[etype] = datetime.strptime(buf, "%Y-%m-%d %H:%M:%S")
            except FileNotFoundError:
                self._lastSyncTime[etype] = None

    def _saveLastSyncTime(self, etype):
        syncTimeFile = os.path.join(self._paths[-1], etype, ".sync-time")
        self._lastSyncTime[etype] = datetime.now()
        pathlib.Path(syncTimeFile).write_text(self._lastSyncTime[etype].strftime("%Y-%m-%d %H:%M:%S"))

    def _loadSyncInfo(self, etype):
        if etype not in self._syncInfo:
            try:
                syncInfoFile = os.path.join(self._paths[-1], etype, ".sync-info")
                with open(syncInfoFile, "r") as f:
                    self._syncInfo[etype] = json.load(f)
            except FileNotFoundError:
                self._syncInfo[etype] = {}


class CachedElementBackendBasic(ElementBackendBase):

    def __init__(self, element, element_path):
        super().__init__(element)
        self._path = element_path

    @property
    def path(self):
        return self._path

    def update(self):
        assert False

    def get_last_update_time(self):
        try:
            syncTimeFile = os.path.join(self._path, ".last-update-time")
            buf = pathlib.Path(syncTimeFile).read_text()
            return datetime.strptime(buf, "%Y-%m-%d %H:%M:%S")
        except FileNotFoundError:
            return None

    def get_parts(self):
        return []

    def part_is_optional(self, part):
        assert False

    def part_get_container_part(self, part):
        assert False

    def part_get_last_update_time(self, part):
        assert False


class CachedElementBackendWithParts(ElementBackendBase):

    def __init__(self, element, element_path):
        super().__init__(element)
        self._path = element_path

    @property
    def path(self):
        return self._path

    def update(self):
        assert False

    def get_last_update_time(self):
        ret = None
        for p in self.get_parts():
            ptime = p.get_last_update_time()
            if ret is None or ptime > ret:
                ret = ptime
        return ret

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
