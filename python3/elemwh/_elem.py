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


class Element(TypedDict):

    def __init__(self):
        self._status = 0                # 0 - creating | 1 - complementing | 2 - frozen

    @abc.abstractmethod
    def need_complement(self):
        pass

    @abc.abstractmethod
    def check_valid(self):
        pass

    @abc.abstractmethod
    def _key_attrs(self):
        pass

    def __hash__(self):
        return hash(self._key_attrs())

    def __repr__(self):
        return '<%s %s @%#8x>' % (self.__class__.__name__, "", id(self))        # FIXME: "" should be value of key attributes

    def __eq__(self, other):
        return False                                                            # FIXME: should compare all key attributes

    def __ne__(self, other):
        return not self.__eq__(other)


class ElementPropertyCountry:
    pass

class ElementPropertyLanguage:
    pass

class ElementPropertyLanguageList(List[ElementPropertyLanguage]):
    pass

class ElementPropertyUrl:
    pass

class ElementPropertyImageData:
    pass


class IPTVLiveSource(Element, total=False):
    """IPTV Live Source element"""

    name: str
    country: ElementPropertyCountry
    language: ElementPropertyLanguage
    languages: ElementPropertyLanguageList
    description: str
    homepage: ElementPropertyUrl
    icon_file: ElementPropertyUrl
    icon_data: ElementPropertyImageData
    url: ElementPropertyUrl
    network_quanlity: int

    def need_complement(self):
        assert "name" in self
        assert "url" in self

        if "country" not in self:
            return True
        if "language" not in self and "languages" not in self:
            return True
        if "description" not in self:
            return True
        if "homepage" not in self:
            return True
        if "icon_file" not in self and "icon_data" not in self:
            return True
        return False

    def check_valid(self):
        if "name" not in self:
            return False
        if "url" not in self:
            return False
        return True

    def _key_attrs(self):
        return (self.url)       # FIXME


class RetroGame(Element):
    """Retro Game element"""

    __element_properties__ = (
        "name", "names", "platform", "language", "languages", "default_language", "description",
        "homepage", "release_year", "release_date", "icon_file", "icon_data", "cover_file", "cover_data",
    )

    def need_complement(self):
        assert "name" in self
        assert "url" in self

        if "country" not in self:
            return True
        if "language" not in self and "languages" not in self:
            return True
        if "description" not in self:
            return True
        if "homepage" not in self:
            return True
        if "icon_file" not in self and "icon_data" not in self:
            return True
        return False

    def check_valid(self):
        if "name" not in self:
            return False
        if "url" not in self:
            return False
        return True

    def _key_attrs(self):
        return (self.url)       # FIXME



class LiteraryBook(Element):
    pass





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

    def get_id(self):
        return self._id

    def get_name(self):
        return self._name

    def get_country(self):
        return self._country

    def get_language(self):
        return self._language

    def get_homepage(self):
        return self._homepage

    def get_icon_file(self):
        return self._iconFile

    def get_url(self):
        return self._url

    def __hash__(self):
        return hash(self._all_attrs())

    def __repr__(self):
        return '<%s id=%s name=\'%s\' @%#8x>' % (self.__class__.__name__, self._id, self._name, id(self))

    def __str__(self):
        return self._id

    def __eq__(self, other):
        return isinstance(other, Source) and self._id == other._id

    def __ne__(self, other):
        return not self.__eq__(other)

    def _all_attrs(self):
        return (self.platform_name, self.game_name)













import UserDict

class ReadOnlyDict(UserDict.IterableUserDict):
	def __setitem__(self, key, item): raise TypeError
	def __delitem__(self, key): raise TypeError
	def clear(self): raise TypeError
	def pop(self, key, *args): raise TypeError
	def popitem(self): raise TypeError
	
	def update(self, dict=None):
		if dict is None:
			pass
		elif isinstance(dict, UserDict.UserDict):
			self.data = dict.data
		elif isinstance(dict, type({})):
			self.data = dict
		else:
			raise TypeError