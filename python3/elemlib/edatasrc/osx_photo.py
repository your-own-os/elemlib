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


from elemlib import EwProvider
from elemlib import ElementWallpaper


class ProviderImpl(EwProvider):

    @property
    def name(self):
        return "osx.photo"

    @property
    def description(self):
        return "Classic desktop pictures modernized in 6K resolution and P3 Color Gamut"

    @property
    def homepage(self):
        return "https://osx.photo"

    @property
    def priority(self):
        return self.PRIORITY_DEFAULT

    @property
    def supported_element_types(self):
        return ["wallpaper"]

    @property
    def supported_dir_types(self):
        return [DirType.SYSTEM, DirType.USER]

    @property
    def sync_interval(self):
        return Util.toSeconds("4w")

    def sync(self, common):
        common.add(ElementWallpaper({
            "name": "Leopard",
            "usage": "simple",
            "files_by_resolution": {
                "6016x3760": "https://osx.photo/assets/A_La_Carte/6K/Leopard(6K).jpg",
                "3207x3208": "https://osx.photo/assets/A_La_Carte/iPad/Leopard(iPad).jpg",
                "1627x3520": "https://osx.photo/assets/A_La_Carte/iPhone/Leopard(iPhone).jpg",
            },
        }))
        common.add(ElementWallpaper({
            "name": "SnowLeopard",
            "usage": "simple",
            "files_by_resolution": {
                "6016x3760": "https://osx.photo/assets/A_La_Carte/6K/SnowLeopard(6K)(v2).jpg",
                "3207x3208": "https://osx.photo/assets/A_La_Carte/iPad/SnowLeopard(iPad)(v2).jpg",
                "1627x3520": "https://osx.photo/assets/A_La_Carte/iPhone/SnowLeopard(iPhone)(v2).jpg",
            },
        }))
        common.add(ElementWallpaper({
            "name": "Lion",
            "usage": "simple",
            "files_by_resolution": {
                "6016x3760": "https://osx.photo/assets/A_La_Carte/6K/Lion(6K)(v2).jpg",
                "3207x3208": "https://osx.photo/assets/A_La_Carte/iPad/Lion(iPad)(v2).jpg",
                "1627x3520": "https://osx.photo/assets/A_La_Carte/iPhone/Lion(iPhone)(v2).jpg",
            },
        }))
        common.add(ElementWallpaper({
            "name": "Mountain",
            "usage": "simple",
            "files_by_resolution": {
                "6016x3760": "https://osx.photo/assets/A_La_Carte/6K/Mountain(6K).jpg",
                "3207x3208": "https://osx.photo/assets/A_La_Carte/iPad/Mountain(iPad).jpg",
                "1627x3520": "https://osx.photo/assets/A_La_Carte/iPhone/Mountain(iPhone).jpg",
            },
        }))

    def is_sync_aged(self, common):
        return False
