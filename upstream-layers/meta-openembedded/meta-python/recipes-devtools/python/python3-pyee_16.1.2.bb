SUMMARY = "A rough port of Node.js's EventEmitter to Python with a few tricks of its own"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=b2b1cc8797dff32cec5d783148fceab5"

DEPENDS = "python3-setuptools-scm-native"
SRC_URI[sha256sum] = "4f5a310ecb8200aa9c35ee9332c964ab3eb241f1572e7c259fe7050f5c9a62b8"

SRC_URI += "file://run-ptest"

inherit pypi python_hatchling ptest-python-pytest

DEPENDS += "python3-wheel-native"

RDEPENDS:${PN} += "python3-typing-extensions"

RDEPENDS:${PN}-ptest += "\
    python3-pytest-asyncio \
    python3-twisted \
"
