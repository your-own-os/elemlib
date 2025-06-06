#!/usr/bin/python3

import sys
import distutils.util
from setuptools import setup

# check linux platform
platform = distutils.util.get_platform()
if not platform.startswith('linux'):
    sys.stderr.write("This module is not available on %s\n" % platform)
    sys.exit(1)

# Do setup
setup(
    name='elemlib',
    version='0.0.1',
    description="It's an element library, literally.",
    author='Fpemud',
    author_email='fpemud@sina.com',
    url='http://github.com/your-own-os/elemlib',
    download_url='',
    license='GPLv3 License',
    platforms='Linux',
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'License :: OSI Approved :: GPLv3 License',
        'Intended Audience :: Developers',
        'Natural Language :: English',
        'Operating System :: POSIX :: Linux',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
        'Topic :: Software Development :: Libraries :: Python Modules',
    ],
    packages=[
        'elemlib',
        'elemlib.edatasrc',
        'elemlib.etype',
    ],
    package_dir={
        'elemlib': 'python3/elemlib',
        'elemlib.edatasrc': 'python3/elemlib/edatasrc',
        'elemlib.etype': 'python3/elemlib/etype',
    }
)
