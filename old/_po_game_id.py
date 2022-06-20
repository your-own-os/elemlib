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


import re
import enum


def is_valid_platform_name(s):
    assert isinstance(s, str)
    return s in [               # FIXME: use Platform enum
        "gba",              
        "fc",
        "n64",
        "dos",              
    ]


def is_valid_game_name(s):
    assert isinstance(s, str)
    return _game_name_re.fullmatch(s)


class GameId:
    """platform-name/game-name, which represents a specific Game

    :ivar platform-name: str platform name
    :ivar game-name: str game name
    """

    class Platform(enum.Enum):
        DOS = "dos"         # PC + MS-DOS
        GBA = "gba"         # Game Boy Advanced
        WIN32 = "win32"     # PC + MS-Windows


    def __init__(self, *args, _do_check=True):
        """
        Can be called with one string or with two string args.

        If called with one arg that is the "platform-name/game-name" string.

        If called with two args they are the platform-name and game-name components respectively.

        _do_check=False is for internal use only, to raise performance
        """

        if len(args) == 1:
            assert _do_check
            try:
                platform, gname = args[0].rsplit("/", 1)
            except ValueError:
                raise TypeError("no platform-name component")     # occurs if the rsplit yields only one item
        elif len(args) == 2:
            if _do_check:
                if any([not isinstance(x, str) for x in args]):
                    raise TypeError(f"all args must be strings, got {args!r}")

            platform = args[0]
            if isinstance(platform, self.Platform):
                platform = platform.value

            gname = args[1]

            if _do_check:
                if not is_valid_platform_name(platform):
                    raise TypeError("invalid platform-name component")
                if not is_valid_game_name(gname):
                    raise TypeError("invalid game-name component")
        else:
            raise TypeError(f"GameId takes platform-name/game-name string or separate components as arguments: got {args!r}")

        self._platform_name = platform
        self._game_name = gname

    @property
    def platform_name(self):
        return self._platform_name

    @property
    def game_name(self):
        return self._game_name

    def __hash__(self):
        return hash(self._all_attrs())

    def __repr__(self):
        return '<%s key=%s @%#8x>' % (self.__class__.__name__, self._platform_name + "/" + self._game_name, id(self))

    def __str__(self):
        return self.cp_str

    def __eq__(self, other):
        return isinstance(other, GameId) and self._all_attrs() == other._all_attrs()

    def __ne__(self, other):
        return not self.__eq__(other)

    def _all_attrs(self):
        return (self._platform_name, self._game_name)


class InvalidGameId(ValueError):
    """GameId with unsupported characters or format."""

    def __init__(self, game_id, err=None):
        self._game_id = game_id
        self._err = err
        super().__init__(str(self))

    @property
    def game_id(self):
        return self._game_id

    @property
    def err(self):
        return self._err

    def __str__(self):
        msg = f'invalid GameId: {self._game_id!r}'
        if self._err is not None:
            msg += f': {self._err}'
        return msg


_platform_name_re = re.compile(r"^(?:[a-zA-Z0-9][-a-zA-Z0-9+._]*(?:/(?!$))?)+$")                    # FIXME: change to lazy+compile + weak-ref, snakeoil.demandload.demand_compile_regexp() doesn't have variable form

_game_name_re = re.compile(r"^[a-zA-Z0-9+_]+$")                                                     # FIXME: change to lazy+compile + weak-ref? test performance first
