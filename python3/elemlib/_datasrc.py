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


def dirTypeCheck(func):
    def wrapper(self, dir_type, *args, **kwargs):
        assert dir_type in self.supported_dir_types
        return func(self, dir_type, *args, **kwargs)
    return wrapper


def etypeCheck(func):
    def wrapper(self, etype, *args, **kwargs):
        assert etype in self.supported_etypes
        return func(self, etype, *args, **kwargs)
    return wrapper


class DataSourceBase(abc.ABC):

    @property
    @abc.abstractmethod
    def name(self):
        pass

    @property
    @abc.abstractmethod
    def description(self):
        pass

    @property
    @abc.abstractmethod
    def homepage(self):
        pass

    @property
    @abc.abstractmethod
    def supported_etypes(self):
        pass

    @property
    @abc.abstractmethod
    def supported_dir_types(self):
        pass

    @etypeCheck
    @abc.abstractmethod
    def get_priority(self, etype):
        pass

    @etypeCheck
    @abc.abstractmethod
    def map_element(self, etype, esource, eindex):
        pass

    @etypeCheck
    @abc.abstractmethod
    def map_element_reverse(self, etype, eindex):
        pass

    @etypeCheck
    @abc.abstractmethod
    def retrieve_sync_data_last_update_time(self, etype):
        # get last update time on cloud side
        pass

    @etypeCheck
    @abc.abstractmethod
    def update_sync_data(self, etype, db_conn_rw):
        pass

    @etypeCheck
    @abc.abstractmethod
    def get_element_part_url(self, etype, eindex, pname, db_conn_r):
        # can return None, means it can only be used locally
        pass

    @dirTypeCheck
    @etypeCheck
    @abc.abstractmethod
    def is_element_part_cache_update_needed(self, dir_type, etype, eindex, pname, db_conn_r):
        # always return False if it is not cacheable
        pass

    @dirTypeCheck
    @etypeCheck
    @abc.abstractmethod
    def is_element_part_cache_newest(self, dir_type, etype, eindex, pname, db_conn_r):
        # always return True if it is not cacheable
        pass

    @dirTypeCheck
    @etypeCheck
    @abc.abstractmethod
    def get_element_part_cache_path_and_last_update_time(self, dir_type, etype, eindex, pname):
        # (None, None): means it is not cached or it is not cacheable
        # last_update_time is not cache operation finish time, is batch cache operation start time
        pass

    @dirTypeCheck
    @etypeCheck
    @abc.abstractmethod
    def cache_element_part(self, dir_type, etype, eindex, pname, cache_time):
        # raise CacheError if it is not cacheable
        pass

    @dirTypeCheck
    @etypeCheck
    @abc.abstractmethod
    def uncache_element_part(self, dir_type, etype, eindex, pname):
        pass

    @dirTypeCheck
    @etypeCheck
    @abc.abstractmethod
    def clean(self, dir_type, etype, all_cache=False):
        pass
