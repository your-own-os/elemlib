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
import json
import mrget
import ftplib
import urllib
from datetime import datetime
from .._edatasrc import DataSourceBase


class DataSource(DataSourceBase):

    @property
    def name(self):
        return "librungame-repacks"

    @property
    def description(self):
        return "Game Repacks for librungame"

    @property
    def homepage(self):
        return "mirror://librungame-repacks"

    @property
    def priority(self):
        return self.PRIORITY_DEFAULT

    @property
    def supported_etypes(self):
        return ["game-data"]

    @property
    def supported_dir_types(self):
        return [DirType.SYSTEM, DirType.USER]

    @property
    def sync_interval(self):
        return Util.toSeconds("4w")

    @property
    def retrieve_sync_data_last_update_time(self):
        return datetime.min

    def retrieve_sync_data(self, etype):
        assert etype == "game-data"

        ret = {}

        def __proc(line):
            ret[line.split()[-1]] = None

        urlList = mrget.target_urls("mirror://librungame-repacks", protocols=["ftp"], max_count=2)
        parsedUrl = urllib.parse.urlparse(urlList[0])
        ftp = ftplib.FTP(parsedUrl.hostname, parsedUrl.port)
        try:
            ftp.login()
            ftp.cwd(parsedUrl.path)
            ftp.retrlines('LIST', __proc)
        finally:
            ftp.quit()

    def retrieve_element_part(self, element_id, part_id, dst_dir):
        pass


