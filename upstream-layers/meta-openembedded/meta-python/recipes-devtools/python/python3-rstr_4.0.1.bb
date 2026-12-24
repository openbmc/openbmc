DESCRIPTION = "Random Strings in Python"
HOMEPAGE = "https://github.com/leapfrogonline/rstr"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=5c15c04f1cdbd42c6152066f0b02102a"

SRC_URI[sha256sum] = "49ba77e388d2974756ce568c60f71118111c12d964ed29d1f06fb3fde3dd8159"

inherit pypi python_setuptools_build_meta

DEPENDS += "python3-wheel-native"

DEPENDS += "python3-setuptools-scm-native"

BBCLASSEXTEND = "native nativesdk"
