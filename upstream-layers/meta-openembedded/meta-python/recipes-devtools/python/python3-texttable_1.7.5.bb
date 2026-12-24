SUMMARY = "module for creating simple ASCII tables"
HOMEPAGE = "https://github.com/foutaise/texttable/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=7a97cdac2d9679ffdcfef3dc036d24f6"

inherit pypi setuptools3

SRC_URI[sha256sum] = "e6f02c0b32912b8537f64a7e12cf49cd6c32b98751e952f49f842260d0792ed9"

BBCLASSEXTEND = "native nativesdk"
