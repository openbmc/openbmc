SUMMARY = "module for creating simple ASCII tables"
HOMEPAGE = "https://github.com/foutaise/texttable/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=7a97cdac2d9679ffdcfef3dc036d24f6"

inherit pypi setuptools3

SRC_URI[sha256sum] = "051b04e9f15b8c778189b035e9e204aaad234de04d41e09df9cc0102abcc85aa"

BBCLASSEXTEND = "native nativesdk"
