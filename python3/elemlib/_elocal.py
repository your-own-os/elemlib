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
from ._handy import Handy, SyncError
from ._ebase import Element, ElementBackendBase
from ._ecloud import ElementBackend


class Library:

    class PriviledgeLevel(enum.Enum):
        SYSTEM = enum.auto()
        SYSTEM_CACHE = enum.auto()
        USER_CACHE = enum.auto()

    def __init__(self, privilege_level):
        assert isinstance(privilege_level, self.PriviledgeLevel)

        selfDir = os.path.dirname(os.path.realpath(__file__))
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
        for fn in os.listdir(os.path.join(selfDir, "edatasrc")):
            if fn == "__init__.py" or not fn.endswith(".py"):
                continue
            modname = fn[:-3]    # remove ".py" extension
            exec("from .edatasrc.%s import DataSource" % (modname))
            self._dataSrcList.append(eval("DataSource()"))

        self._lastSyncTime = {}
        self._syncInfo = {}

        # clear old sync info files for every etype in my directory
        for etype in self.all_etypes:
            syncInfoFile = os.path.join(self._paths[-1], etype, ".sync-info")
            syncTimeFile = os.path.join(self._paths[-1], etype, ".sync-time")
            lastSyncTime = self.__readSyncTime(syncTimeFile)
            if lastSyncTime is not None:
                for p in self._paths[:-1]:
                    syncTimeFile2 = os.path.join(p, etype, ".sync-time")
                    lastSyncTime2 = self.__readSyncTime(syncTimeFile2)
                    if lastSyncTime2 is not None and lastSyncTime2 >= lastSyncTime:
                        Util.forceDelete(syncInfoFile, syncTimeFile)
                        break
            else:
                # ensure that directory is totally clear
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
        self._loadLastSyncTime(etype)

        if self._lastSyncTime[etype] is None:
            return True

        for ds in self._dataSrcList:
            if etype in ds.supported_etypes:
                if ds.get_last_update_time() > self._lastSyncTime[etype]:
                    return True

        return False

    def sync(self, etype):
        if not self.is_sync_needed(etype):
            return

        self._lastSyncTime[etype] = datetime.min
        self._syncInfo[etype] = {}

        for ds in self._dataSrcList:
            if etype not in ds.supported_etypes:
                continue

            self._lastSyncTime[etype] = max(self._lastSyncTime[etype], ds.get_last_update_time())

            for elementId, syncInfo in ds.get_sync_info_for_elements(etype):
                et, ed, ei = Handy.splitElementWildcardOrId(elementId)
                assert et == etype

                if (ed, ei) not in self._syncInfo[etype]:
                    self._syncInfo[etype][(ed, ei)] = syncInfo
                    for v in syncInfo["parts"].values():
                        v["data-source"] = ds.name
                    continue

                # check syncInfo compatiblility
                oldSyncInfo = self._syncInfo[etype][(ed, ei)]
                if syncInfo["backend-class"] != oldSyncInfo["backend-class"]:
                    raise SyncError("data source(s) contains incompatible information for element %s" % (elementId))
                for p in syncInfo["parts"]:
                    if p in oldSyncInfo["parts"]:
                        if syncInfo["parts"][p] != oldSyncInfo["parts"][p]:
                            raise SyncError("data source(s) contains incompatible information for element %s" % (elementId))
                    else:
                        # merge parts
                        oldSyncInfo["parts"][p] = syncInfo["parts"][p]
                        oldSyncInfo["parts"][p]["data-source"] = ds.name

        # save sync info and sync time
        syncInfoFile = os.path.join(self._paths[-1], etype, ".sync-info")
        syncTimeFile = os.path.join(self._paths[-1], etype, ".sync-time")
        pathlib.Path(syncInfoFile).write_text(json.dumps(self._syncInfo[etype], indent=4))  # FIXME: change to xz compressed file
        pathlib.Path(syncTimeFile).write_text(self._lastSyncTime[etype].strftime("%Y-%m-%d %H:%M:%S"))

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
        for fullfn in glob.glob(os.path.join(self._paths[-1], element_wildcard)):
            element_id = fullfn.replace(self._paths[-1] + "/", "", 1)
            e = Element(*Handy.splitElementWildcardOrId(element_id))
            e._attach_backend(ElementBackend(e, fullfn))
            ret.append(e)
        return ret

    def cache_element(self, element_id, cacheOption):
        cloudElem = self.get_element(element_id)
        assert cloudElem is not None

        dstDir = os.path.join(self._paths[-1], element_id)
        os.makedirs(dstDir, exist_ok=True)

        for ds in self._dataSrcList:
            ds.retrieve_element_data(element_id, dstDir, cacheOption)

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
        if etype in self._lastSyncTime:
            return

        # sync time in the latest storage directory is the latest one
        # fallback to parent storage directory if neccessary
        for p in reversed(self._paths):
            syncTimeFile = os.path.join(p, etype, ".sync-time")
            self._lastSyncTime[etype] = self.__readSyncTime(syncTimeFile)
            if self._lastSyncTime[etype] is not None:
                break

    def _loadSyncInfo(self, etype):
        if etype not in self._syncInfo:
            try:
                syncInfoFile = os.path.join(self._paths[-1], etype, ".sync-info")
                with open(syncInfoFile, "r") as f:
                    self._syncInfo[etype] = json.load(f)
            except FileNotFoundError:
                self._syncInfo[etype] = {}

    def __readSyncTime(self, syncTimeFile):
        try:
            buf = pathlib.Path(syncTimeFile).read_text()
            return datetime.strptime(buf, "%Y-%m-%d %H:%M:%S")
        except FileNotFoundError:
            return None


class CachedElementBackendBasic(ElementBackendBase):

    def __init__(self, element, element_path):
        super().__init__(element)

        self._path = element_path

        self._info = None
        if True:
            # load self._info
            with open(os.path.join(element_path, ".element-info")) as f:
                self._info = json.load(f)
        if True:
            # check self._info
            for p in self._info["parts"]:
                assert isinstance(p, str)
                assert isinstance(self._info["parts"][p].get("optional", False), bool)
            assert "last-update-time" in self._info
            assert len([p for p, v in self._info["parts"] if v.get("container-part", None) is None]) == 1

    @property
    def path(self):
        return self._path

    def get_parts(self):
        return list(self._info["parts"].keys())

    def part_is_optional(self, part):
        return self._info["parts"][part].get("optional", False)

    def part_get_container_part(self, part):
        return self._info["parts"][part].get("container-part", None)

    def part_get_path(self, part):
        assert part in self._info["parts"]
        return self._path

    def part_get_last_update_time(self, part):
        assert part in self._info["parts"]
        return self._info["last-update-time"]


class CachedElementBackendSplittable(ElementBackendBase):

    def __init__(self, element, element_path):
        super().__init__(element)

        self._path = element_path

        self._info = None
        if True:
            # load self._info
            with open(os.path.join(element_path, ".element-info")) as f:
                self._info = json.load(f)
        if True:
            # check self._info
            for p in self._info["parts"]:
                bOptional = self._info["parts"][p].get("optional", False)
                p2 = self._info["parts"][p].get("container-part", None)
                assert isinstance(p, str)
                assert isinstance(bOptional, bool)
                if p2 is None:
                    assert "last-update-time" in self._info["parts"][p]
                else:
                    assert "container-part" not in self._info["parts"][p2]
                    if not bOptional:
                        assert not self._info["parts"][p2].get("optional", False)

    @property
    def path(self):
        return self._path

    def get_parts(self):
        return list(self._info["parts"].keys())

    def part_is_optional(self, part):
        return self._info["parts"][part].get("optional", False)

    def part_get_container_part(self, part):
        return self._info["parts"][part].get("container-part", None)

    def part_get_last_update_time(self, part):
        part2 = self._info["parts"][part].get("container-part", None)
        if part2 is not None:
            part = part2
        return self._info["parts"][part]["last-update-time"]

    def part_get_path(self, part):
        part2 = self._info["parts"][part].get("container-part", None)
        if part2 is not None:
            part = part2
        return os.path.join(self._path, "part-%s" % (part))

    def part_remove(self, part):
        assert self.part_is_optional(part)
        assert self.part_get_container_part(part) is None

        # delete part directory
        Util.forceDelete(self.part_get_path(part))

        # delete part and contained parts in self._info
        del self._info["parts"][part]
        for p in list(self._info["parts"].keys()):
            if self._info["parts"][p].get("container-part", None) == part:
                del self._info["parts"][p]
