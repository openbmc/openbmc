SUMMARY = "Universal character encoding detector"
HOMEPAGE = "https://github.com/PyYoshi/cChardet"
LICENSE = "MPL-1.1"
LIC_FILES_CHKSUM = "file://COPYING;md5=6ecda54f6f525388d71d6b3cd92f7474"

SRC_URI[sha256sum] = "6405909b3baea2dca12bac4e5d431b6d9779b29f828832f91fe3c644581b27e7"

inherit pypi python_setuptools_build_meta cython

BBCLASSEXTEND = "native nativesdk"
