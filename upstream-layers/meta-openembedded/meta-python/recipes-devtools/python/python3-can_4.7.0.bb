SUMMARY = "Controller Area Network (CAN) interface module for Python"
HOMEPAGE = "https://github.com/hardbyte/python-can"
SECTION = "devel/python"
LICENSE = "LGPL-3.0-only"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=e6a600fd5e1d9cbde2d983680233ad02"

SRC_URI[sha256sum] = "081931457a878fc5620e3214752288360dd2b300a0d51e44e7fc2bec7530e8f4"

PYPI_PACKAGE = "python-can"

inherit pypi python_setuptools_build_meta

DEPENDS += "python3-setuptools-scm-native"

RDEPENDS:${PN} += "\
    python3-aenum \
    python3-asyncio \
    python3-codecs \
    python3-compression \
    python3-ctypes \
    python3-fcntl \
    python3-json \
    python3-logging \
    python3-misc \
    python3-msgpack \
    python3-netserver \
    python3-packaging \
    python3-setuptools \
    python3-sqlite3 \
    python3-typing-extensions \
    python3-wrapt \
"
