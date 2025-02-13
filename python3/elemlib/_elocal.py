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
from ._ebase import Element, CachedElementBackendBase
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

        self._syncDataLastUpdateTime = {}
        self._syncData = {}

        # clear old sync files in every etype in my directory
        for etype in self.all_etypes:
            lastSyncTime = self.__readSyncDataLastUpdateTimeFile(self._paths[-1], etype)
            if lastSyncTime is not None:
                for p in self._paths[:-1]:
                    lastSyncTime2 = self.__readSyncDataLastUpdateTimeFile(p, etype)
                    if lastSyncTime2 is not None and lastSyncTime2 >= lastSyncTime:
                        self.__deleteSyncDataFile(self._paths[-1], etype)
                        self.__deleteSyncDataLastUpdateTimeFile(self._paths[-1], etype)
                        break
            else:
                # ensure that directory is totally clear
                self.__deleteSyncDataFile(self._paths[-1], etype)

    def dispose(self):
        del self._syncData
        del self._syncDataLastUpdateTime
        del self._dataSrcList
        del self._paths

    @property
    @functools.cache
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

    def is_sync_needed(self, etype):
        self._loadSyncDataLastSyncTime(etype)

        if self._syncDataLastUpdateTime[etype] is None:
            return True

        for ds in self._dataSrcList:
            if etype in ds.supported_etypes:
                if ds.retrieve_sync_data_last_update_time() > self._syncDataLastUpdateTime[etype]:
                    return True

        return False

    def sync(self, etype):
        if not self.is_sync_needed(etype):
            return

        self._syncDataLastUpdateTime[etype] = datetime.min
        self._syncData[etype] = {}

        for ds in self._dataSrcList:
            if etype not in ds.supported_etypes:
                continue

            self._syncDataLastUpdateTime[etype] = max(self._syncDataLastUpdateTime[etype], ds.get_last_update_time())

            for elementId, syncInfo in ds.retrieve_sync_data(etype):
                et, ed, ei = Handy.splitElementId(elementId)
                assert et == etype

                if (ed, ei) not in self._syncData[etype]:
                    self._syncData[etype][(ed, ei)] = syncInfo
                    for v in syncInfo["parts"].values():
                        v["data-source"] = ds.name
                    continue

                # check syncInfo compatiblility
                oldSyncInfo = self._syncData[etype][(ed, ei)]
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

        # save sync files
        self.__writeSyncDataFile(self._paths[-1], etype, self._syncData[etype])
        self.__writeSyncDataLastUpdateTimeFile(self._paths[-1], etype, self._syncDataLastUpdateTime[etype])

    def get_element(self, element_id):
        etype, edatabase, eindex = Handy.splitElementId(element_id)
        self._loadSyncData(etype)

        ret = Element(etype, edatabase, eindex)
        ret._attach_backend(ElementBackend(ret, self._syncData[etype][(edatabase, eindex)]))
        return ret

    def get_elements(self, element_wildcard):
        etype, edatabase, eindex = Handy.splitElementId(element_wildcard)
        self._loadSyncData(etype)

        ret = []
        for et in self.all_etypes:
            if not fnmatch.fnmatch(et, etype):
                continue
            for k, syncInfo in self._syncData[et].items():
                if not fnmatch.fnmatch(k[0], edatabase) or not fnmatch.fnmatch(k[1], eindex):
                    continue
                e = Element(et, k[0], k[1])
                e._attach_backend(ElementBackend(e, syncInfo))
                ret.append(e)
        return ret

    def get_cached_element(self, element_id):
        etype, edatabase, eindex = Handy.splitElementId(element_id)
        fulldn = os.path.join(self._paths[-1], etype, edatabase, eindex)
        if os.path.exists(fulldn):
            ret = Element(etype, edatabase, eindex)
            ret._attach_backend(DefaultCachedElementBackend(ret, fulldn))
            return ret
        else:
            return None

    def get_cached_elements(self, element_wildcard):
        ret = []
        for fulldn in glob.glob(os.path.join(self._paths[-1], element_wildcard)):
            element_id = fulldn.replace(self._paths[-1] + "/", "", 1)
            e = Element(*Handy.splitElementId(element_id))
            e._attach_backend(ElementBackend(e, fulldn))
            ret.append(e)
        return ret

    def cache_element(self, element_id, cacheOption):
        cloudElem = self.get_element(element_id)
        if cloudElem is None:
            raise ValueError("element \"%s\" not found" % (element_id))

        dstDir = os.path.join(self._paths[-1], element_id)
        os.makedirs(dstDir, exist_ok=True)

        # FIXME: get parts from every data source
        for ds in self._dataSrcList:
            ds.retrieve_element_part(element_id, dstDir, cacheOption)

    def remove_cached_element(self, element_id):
        # remove element directory
        fulldn = os.path.join(self._path[-1], element_id)
        Util.forceDelete(fulldn)

        # remove edatabase directory if neccessary
        fulldn = os.path.dirname(fulldn)
        Util.removeEmptyDir(fulldn)

        # don't remove etype directory
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.dispose()

    def _loadSyncDataLastSyncTime(self, etype):
        if etype in self._syncDataLastUpdateTime:
            return

        # sync time in the latest storage directory is the latest one
        # fallback to parent storage directory if neccessary
        for p in reversed(self._paths):
            ret = self.__readSyncDataLastUpdateTimeFile(p)
            if ret is not None:
                self._syncDataLastUpdateTime[etype] = ret
                return

    def _loadSyncData(self, etype):
        if etype in self._syncData:
            return

        # sync data in the latest storage directory is the latest one
        # fallback to parent storage directory if neccessary
        for p in reversed(self._paths):
            ret = self.__readSyncDataFile(p, etype)
            if ret is not None:
                self._syncData[etype] = ret
                return

    def __readSyncDataLastUpdateTimeFile(self, path, etype):
        fullfn = os.path.join(path, etype, ".sync-data-last-update-time")
        try:
            buf = pathlib.Path(fullfn).read_text()
            return datetime.strptime(buf, "%Y-%m-%d %H:%M:%S")
        except FileNotFoundError:
            return None

    def __writeSyncDataLastUpdateTimeFile(self, path, etype, value):
        fullfn = os.path.join(path, etype, ".sync-data-last-update-time")
        pathlib.Path(fullfn).write_text(value.strftime("%Y-%m-%d %H:%M:%S"))

    def __deleteSyncDataLastUpdateTimeFile(self, path, etype):
        fullfn = os.path.join(path, etype, ".sync-data-last-update-time")
        Util.forceDelete(fullfn)

    def __readSyncDataFile(self, path, etype):
        fullfn = os.path.join(path, etype, ".sync-data")
        try:
            with open(fullfn, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return None

    def __writeSyncDataFile(self, path, etype, data):
        fullfn = os.path.join(path, etype, ".sync-data")
        pathlib.Path(fullfn).write_text(json.dumps(data, indent=4))  # FIXME: change to xz compressed file

    def __deleteSyncDataFile(self, path, etype):
        fullfn = os.path.join(path, etype, ".sync-data")
        Util.forceDelete(fullfn)


class DefaultCachedElementBackend(CachedElementBackendBase):

    def __init__(self, element, element_path):
        super().__init__(element)

        self._path = element_path

        # load self._info
        self._info = {}
        with open(os.path.join(self._path, ".element-info")) as f:
            self._info = json.load(f)

        # check self._info
        if len(self._info["parts"]) < 1:
            raise InvalidCachedElement("no part")

        # check self._info
        for partId, partData in self._info["parts"].items():
            if not Handy.checkPartId(k):
                raise InvalidCachedElement("invalid part-id exists")

            if partData.get("void", False):
                raise InvalidCachedElement("optional part exists")

            for embedPartId in partData.get("embed-parts", []):
                if embedPartId == partId:
                    raise InvalidCachedElement("invalid embed-part-id exists")
                if embedPartId not in self._info["parts"]:
                    raise InvalidCachedElement("invalid embed-part-id exists")

        # check self._info
        if len(self._info["parts"]) > 1:

        else:
            partId, partData = Util.dictSingleGet(self._info["parts"])

            if partData.get("void", False):
                raise InvalidCachedElement("all parts are optional")





        assert(len([v for v in self._info["parts"].values() if len(v.get("embed-parts", [])) == 0]) == 1)

    def get_description(self):
        return self._info.get("description", "")

    def get_parts(self):
        return [self.get_part(x) for x in self._info["parts"]]

    def has_part(self, part_id):
        return part_id in self._info["parts"]

    @functools.cache
    def get_part(self, part_id):
        assert self.has_part(part_id)
        return ElementPart(self._elem, part_id)

    def part_is_exclusive_part(self, part_id):
        return self._info["parts"][part_id].get("exclusive", True)

    def part_is_void_part(self, part_id):
        return self._info["parts"][part_id].get("void", False)

    def part_get_embed_part_ids(self, part_id):
        assert False

    def get_path(self):
        return self._path

    def part_get_path(self, part_id):
        assert part_id in self._info["parts"]
        return self._path

    def part_is_update_needed(self, part_id):
        assert part_id in self._info["parts"]
        return False


# deprecated
class CachedElementBackendSplittable(CachedElementBackendBase):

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
                bOptional = self._info["parts"][p].get("void", False)
                assert isinstance(p, str)
                assert isinstance(bOptional, bool)
                if p2 is None:
                    assert "last-update-time" in self._info["parts"][p]
                else:
                    if not bOptional:
                        assert not self._info["parts"][p2].get("void", False)

    @property
    def path(self):
        return self._path

    def get_parts(self):
        return list(self._info["parts"].keys())

    def part_is_exclusive_part(self, part_id):
        return self._info["parts"][part_id].get("exclusive", True)

    def part_is_void_part(self, part_id):
        return self._info["parts"][part_id].get("void", False)

    def part_get_embed_part_ids(self, part_id):
        assert False

    def part_is_update_needed(self, part_id):
        part2 = self._info["parts"][part_id].get("container-part", None)
        if part2 is not None:
            part = part2
        return self._info["parts"][part_id]["last-update-time"]

    def part_get_path(self, part_id):
        part2 = self._info["parts"][part_id].get("container-part", None)
        if part2 is not None:
            part = part2
        return os.path.join(self._path, "part-%s" % (part_id))

    def part_remove(self, part_id):
        assert self.part_is_void_part(part_id)
        # assert self.part_get_container_part(part) is None     FIXME

        # delete part directory
        Util.forceDelete(self.part_get_path(part_id))

        # delete part and contained parts in self._info
        del self._info["parts"][part]
        for p in list(self._info["parts"].keys()):
            if self._info["parts"][p].get("container-part", None) == part:
                del self._info["parts"][p]
