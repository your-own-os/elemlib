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


from datetime import datetime


class GameInfo:
    """Game information"""

    @classmethod
    def is_valid_platform(platform_name):
        platforms = [
            '3DO Interactive Multiplayer',
            'Amstrad CPC',                                                                                   
            'Arcade',                                                                       
            'Atari 2600',                                                          
            'Atari 5200',                                                                
            'Atari 7800',                                                           
            'Atari 800',                                                           
            'Atari Jaguar',                                            
            'Atari Lynx',
            'Bally Astrocade',
            'Brutal Doom 2',
            'ColecoVision',
            'Commodore 64',
            'Commodore Amiga',
            'Commodore Amiga CD32',
            'Daphne',
            'Duke Nukem 3D',
            'Fairchild Channel F',
            'GCE Vectrex',
            'Magnavox Odyssey 2',
            'Mattel Intellivision',
            'Microsoft MSX',
            'Microsoft MSX2',
            'MS-DOS',
            'NEC PC Engine',
            'NEC PC Engine SuperGrafx',
            'NEC PC Engine-CD',
            'NEC TurboGrafx-16',
            'NEC TurboGrafx-CD',
            'Nintendo 3DS',
            'Nintendo 64',
            'Nintendo 64DD',
            'Nintendo DS',
            'Nintendo Entertainment System',
            'Nintendo Famicom',
            'Nintendo Famicom Disk System',
            'Nintendo Game & Watch',
            'Nintendo Game Boy',
            'Nintendo Game Boy Advance',
            'Nintendo Game Boy Color',
            'Nintendo Gamecube',
            'Nintendo Satellaview',
            'Nintendo Virtual Boy',
            'OpenBOR',
            'Project64',
            'SNK Neo Geo AES',
            'SNK Neo Geo CD',
            'SNK Neo Geo Pocket',
            'SNK Neo Geo Pocket Color',
            'Sega 32X',
            'Sega Game Gear'
            'Sega Genesis',
            'Sega Mark III',
            'Sega Master System',
            'Sega Megadrive (Japan)',
            'Sega Naomi',
            'Sega SG-1000',
            'Sammy Atomiswave',
            'ScummVM',                          # is it really a physical platform?
            'Sega CD',
            'Sega Dreamcast',
            'Sega Saturn',
            'Sony PSP',
            'Sony PSP Minis'
            'Sony PlayStation',
            'Sony Playstation 2',
            'Super Famicom',
            'Super Nintendo Entertainment System',
            'Ultimate Doom',
            'WonderSwan',
            'WonderSwan Color',
        ]

    @classmethod
    def from_parameters(cls, **kwargs):
        return cls.from_dict(kwargs)

    @classmethod
    def from_dict(cls, data):
        ret = cls()

        ret._platform = data["platform"]
        if True:
            assert cls.is_valid_platform(ret._platform)

        # self._defaultLang
        ret._defaultLang = data.get("default_language", "en_US")
        if True:
            # FIXME: assert valid language
            pass

        # self._nameDict
        ret._nameDict = data.get("names")
        if True:
            assert isinstance(ret._nameDict, dict)
            assert ret._defaultLang in ret._nameDict

        # self._releaseYear is int, accept int or str
        ret._releaseYear = data.get("release_year")
        if ret._releaseYear is not None:
            if isinstance(ret._releaseYear, int):
                pass
            elif isinstance(ret._releaseYear, str):
                ret._releaseYear = int(ret._releaseYear)
            else:
                assert False
            assert 1000 <= ret._releaseYear <= 9999

        # ret._releaseDate is datetime, accept datetime or str
        ret._releaseDate = data.get("release_date")
        if ret._releaseDate is not None:
            if isinstance(ret._releaseDate, datetime):
                pass
            elif isinstance(ret._releaseDate, str):
                ret._releaseDate = datetime.strptime("%Y-%m-%d")
            else:
                assert False

        # ret._fileInfoDict
        ret._fileInfoDict = data.get("files")
        # FIXME: do check

        # ret._runner
        ret._runner = None

    def __init__(self, _do_check=True):
        self._defaultLang = None
        self._nameDict = None
        self._releaseYear = None
        self._releaseDate = None
        self._fileInfoDict = None
        self._runner = None

    def get_name(self, lang=None):
        return self._nameDict[self._defaultLang if lang is None else lang]

    def get_platform(self):
        return self._platform

    def get_default_language(self):
        return self._defaultLang

    def get_homepage(self):
        # FIXME
        return None

    def get_wiki_page(self):
        # FIXME
        return None

    def get_release_date(self):
        if self._releaseDate is not None:
            return self._releaseDate
        elif self._releaseYear is not None:
            return datetime(year=self._releaseYear)
        else:
            return None

    def get_files(self):
        return None

    def get_runner(self):
        return self._runner

    def __hash__(self):
        return hash(self._all_attrs())

    def __repr__(self):
        return '<%s key=%s @%#8x>' % (self.__class__.__name__, self.platform_name + " / " + self.game_name, id(self))

    def __str__(self):
        return self.cp_str

    def __eq__(self, other):
        return isinstance(other, GameInfo) and self._all_attrs() == other._all_attrs()

    def __ne__(self, other):
        return not self.__eq__(other)

    def _all_attrs(self):
        return (self.platform_name, self.game_name)


class GameFileInfo:

    class StandardType:
        MAIN_GAME_DATA = "main-game-data"
        COVER = "cover"

    class StandardProperty:
        NAME = "name"
        URL = "url"
        SIZE = "size"
        HASH_SHA256 = "hash-sha256"

    def __init__(self):
        pass

    def get_property(self, property_name):
        pass


class InvalidGameInfo(ValueError):
    """GameId with unsupported characters or format."""

    def __init__(self, game_id, err=None):
        self.atom = game_id
        self.err = err
        super().__init__(str(self))

    def __str__(self):
        msg = f'invalid GameId: {self.game_id!r}'
        if self.err is not None:
            msg += f': {self.err}'
        return msg
