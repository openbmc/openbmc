SUMMARY = "Python's missing debug print command, and more."
DESCRIPTION = "Python's missing debug print command, and more."
HOMEPAGE = "https://github.com/samuelcolvin/python-devtools"
SECTION = "devel/python"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3c69d58fa5f4ff0b4244368d39546751"

# the PyPI archive has no tests
SRC_URI = "git://github.com/samuelcolvin/python-devtools;branch=main;protocol=https;tag=v${PV}"
SRCREV = "bdf2bc019b27f10a2bcb3ccf12df6d60597c3b14"

UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>\d+(\.\d+)+)$"

CVE_PRODUCT = "python:devtools"

inherit python_uv_build ptest-python-pytest

RDEPENDS:${PN}-ptest += "\
    python3-core \
    python3-executing \
    python3-numpy \
    python3-asttokens \
    python3-pygments \
    python3-pytest-mock \
    python3-multidict \
"

RDEPENDS:${PN} += "python3-statistics"

BBCLASSEXTEND = "native nativesdk"
