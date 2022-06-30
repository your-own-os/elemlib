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


class EwElement:

    """
    EwElement acts as a read only dict, so it can be easily converted to json.
    all business properties can also be access as object property.
    """

    class Property:

        @abc.abstractmethod
        @property
        def value(self):
            pass

        @abc.abstractmethod
        def check_valid(self):
            pass

    def __init__(self):
        # convert cls.__element_properties__ to structured data
        if isinstance(self.__element_properties__, str):
            pass

        self._status = 0                # 0 - creating | 1 - complementing | 2 - frozen

        self._attrValueDict = {}

        self._hashAttrTuple = ()

    @abc.abstractmethod
    def get_element_type(self):
        pass

    @abc.abstractmethod
    def need_complement(self):
        pass

    @abc.abstractmethod
    def check_valid(self):
        pass

    def set_property(self, property_name, value):
        assert property_name in self.__element_properties__

        if self._status == 0:
            self._attrValueDict[property_name] = value
        elif self._status == 1:
            if not self.__element_properties__[property_name].complementable:
                raise EwElementPropertyIsFrozen(property_name)
            self._attrValueDict[property_name] = value
        elif self._status == 2:
            raise EwElementPropertyIsFrozen(property_name)
        else:
            assert False

    @abc.abstractmethod
    def _equal(self, other):
        pass

    @abc.abstractmethod
    def _less_than(self, other):
        pass

    def __getitem__(self, key):
        assert key in self.__element_properties__
        return self._attrValueDict.get(key, None)

    def __contains__(self, key):
        return key in self._attrValueDict

    def __len__(self, key):
        return len(self._attrValueDict)

    def __repr__(self):
        slist = ["%s=\'%s\'" % (x, self._attrValueDict.get(x, None)) for x in self._hashAttrTuple]
        return '<%s %s @%#8x>' % (self.__class__.__name__, ",".join(slist), id(self))

    def __hash__(self):
        return hash(self._hashAttrs)

    def __eq__(self, other):
        assert isinstance(other, self.__class__)
        return self._equal(other)

    def __ne__(self, other):
        assert isinstance(other, self.__class__)
        return not self._equal(other)

    def __lt__(self, other):
        assert isinstance(other, self.__class__)
        return self._less_than(other)

    def __gt__(self, other):
        assert isinstance(other, self.__class__)
        return not self._less_than(other)


class EwElementCache:





class EwElementError:
    pass


class EwElementPropertyIsFrozen(EwElementError):
    pass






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










