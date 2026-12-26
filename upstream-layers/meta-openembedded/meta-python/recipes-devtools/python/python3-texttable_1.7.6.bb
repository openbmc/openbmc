SUMMARY = "module for creating simple ASCII tables"
HOMEPAGE = "https://github.com/foutaise/texttable/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=7a97cdac2d9679ffdcfef3dc036d24f6"

inherit pypi setuptools3

SRC_URI[sha256sum] = "a14b81555cc1d2fd6d1f4179dd2853d574d15dc1cc96ac038250074e331dd11e"

BBCLASSEXTEND = "native nativesdk"
