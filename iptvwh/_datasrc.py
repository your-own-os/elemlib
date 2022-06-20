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


class DataSource:

    DEFAULT_PRIORITY = 5000

    class FileType(enum.Enum):
        GAME_FILE = enum.auto()
        THUMBNAIL_FILE = enum.auto()
        AUXILLARY_FILE = enum.auto()

    class CommonParameters:

        def __init__(self):
            self.cache_dir = None

    @abc.abstractmethod
    @property
    def name(self):
        pass

    @abc.abstractmethod
    @property
    def priority(self):
        pass

    @abc.abstractmethod
    @property
    def last_sync_datetime(self):
        pass

    @abc.abstractmethod
    def sync(self, common):
        pass

    @abc.abstractmethod
    def list_games(self, common):
        pass

    @abc.abstractmethod
    def has_game(self, common, game_platform, game_name):
        pass

    @abc.abstractmethod
    def get_game_info(self, common, game_platform, game_name):
        pass


class DataSourceError(Exception):
    pass


class DataSourceNotSynchronized(DataSourceError):
    
    def __init__(self, data_source_name):
        self.data_source_name = data_source_name
        super().__init__("data source \"%s\" not synchronized" % (data_source_name))


class BadDataSourceContent(DataSourceError):

    def __init__(self, data_source_name, msg):
        self.data_source_name = data_source_name
        super().__init__(msg)


class GameNotInDataSource(DataSourceError):

    def __init__(self, data_source_name, game_platform, game_name):
        self.data_source_name = data_source_name
        self.game_platform = game_platform
        self.game_name = game_name
        super().__init__("game \"%s\" of platform \"%s\" does not exist in data source \"%s\"" % (game_name, self.game_platform.value, data_source_name))
