SUMMARY = "module for creating simple ASCII tables"
HOMEPAGE = "https://github.com/foutaise/texttable/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=7a97cdac2d9679ffdcfef3dc036d24f6"

inherit pypi setuptools3

SRC_URI[sha256sum] = "b5191c88819aa3a6ef1ffdc22cf80cec773692aee9368a8f44f3471902cab9a0"

BBCLASSEXTEND = "native nativesdk"
