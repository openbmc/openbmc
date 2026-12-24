SUMMARY = "More routines for operating on iterables, beyond itertools"
HOMEPAGE = "https://github.com/erikrose/more-itertools"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3396ea30f9d21389d7857719816f83b5"

SRC_URI[sha256sum] = "cbf08fd0af284dc69718b9b76a8e6203df624d70209ea511e4219d350c856f63"

SRC_URI += "file://run-ptest"

inherit pypi python_flit_core ptest-python-pytest

RDEPENDS:${PN} += " \
    python3-asyncio \
"

RDEPENDS:${PN}-ptest += " \
    python3-misc \
    python3-statistics \
"

BBCLASSEXTEND = "native nativesdk"
