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


def is_valid_category_name(s):
    assert isinstance(s, str)
    return _category_name_re.fullmatch(s)


def is_valid_game_name(s):
    assert isinstance(s, str)
    return _game_name_re.fullmatch(s)


def is_valid_repo_name(s):
    assert isinstance(s, str)
    return True


class GameId:
    """category-name/game-name::repo-name, which represents a specific Game

    :ivar category-name: str category name
    :ivar game-name: str game name
    :ivar repo-name: str repository name
    """

    def __init__(self, *args, _do_check=True):
        """
        Can be called with one string, two string or three string args.

        If called with one arg that is the "category-name/game-name" or "category-name/game-name::repo-name" string.

        If called with two args they are the category-name and game-name components respectively.

        If called with three args they are the category-name, game-name and repo-name components respectively.

        _do_check=False is for internal use only, to raise performance
        """

        if len(args) == 1:
            assert _do_check
            if "::" in args[0]:
                rest, repoName = args[0].rsplit("::", 1)
            else:
                rest, repoName = args[0], None
            try:
                category, gname = rest.rsplit("/", 1)
            except ValueError:
                raise TypeError("no category-name component")     # occurs if the rsplit yields only one item
        elif len(args) == 2:
            category = args[0]
            gname = args[1]
            repoName = None
        elif len(args) == 3:
            category = args[0]
            gname = args[1]
            repoName = args[2]
        else:
            raise TypeError(f"GameId takes category-name/game-name::repo-name string or separate components as arguments: got {args!r}")

        if _do_check:
            if not is_valid_category_name(category):
                raise TypeError("invalid category-name component")
            if not is_valid_game_name(gname):
                raise TypeError("invalid game-name component")
            if repoName is not None:
                if not is_valid_repo_name(repoName):
                    raise TypeError("invalid repo-name component")

        self.category_name = category
        self.game_name = gname
        self.repo_name = repoName

    def __hash__(self):
        return hash(self._all_attrs())

    def __repr__(self):
        return '<%s key=%s @%#8x>' % (self.__class__.__name__, str(self), id(self))

    def __str__(self):
        s = self.category_name + "/" + self.game_name
        if self.repo_name is not None:
            s = s + "::" + self.repo_name
        return s

    def __eq__(self, other):
        return isinstance(other, GameId) and self._all_attrs() == other._all_attrs()

    def __ne__(self, other):
        return not self.__eq__(other)

    def _all_attrs(self):
        return (self.category_name, self.game_name, self.repo_name)


class InvalidGameId(ValueError):
    """GameId with unsupported characters or format."""

    def __init__(self, game_id, err=None):
        self.game_id = game_id
        self.err = err
        super().__init__(str(self))

    def __str__(self):
        msg = f'invalid GameId: {self.game_id!r}'
        if self.err is not None:
            msg += f': {self.err}'
        return msg


_category_name_re = re.compile(r"^(?:[a-zA-Z0-9][-a-zA-Z0-9+._]*(?:/(?!$))?)+$")                    # FIXME: change to lazy+compile + weak-ref, snakeoil.demandload.demand_compile_regexp() doesn't have variable form

_game_name_re = re.compile(r"^[a-zA-Z0-9+_]+$")                                                     # FIXME: change to lazy+compile + weak-ref? test performance first
