SUMMARY = "A rough port of Node.js's EventEmitter to Python with a few tricks of its own"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=b2b1cc8797dff32cec5d783148fceab5"

DEPENDS = "python3-setuptools-scm-native"
SRC_URI[sha256sum] = "2d72d5f560ee9091502ee07d2dcbecc9e90bc72e588ec877a9ba90e432a54438"

inherit pypi python_hatchling ptest-python-pytest

DEPENDS += "python3-wheel-native"

RDEPENDS:${PN} += "python3-typing-extensions"
