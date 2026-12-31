SUMMARY = "Simple library to convert RTF to text"
DESCRIPTION = "striprtf converts Rich Text Format (RTF) files to plain text."
HOMEPAGE = "https://github.com/joshy/striprtf"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=7f34550ca55dff99b9d50c5b28f4c266"

# The PyPI sdist lacks the tests.
SRC_URI = "git://github.com/joshy/striprtf.git;protocol=https;branch=master;tag=v${PV} \
           file://0001-pyproject.toml-Drop-the-upper-limit-on-hatchling.patch \
           "
SRCREV = "3bf7d94328f54381b68ca38fe8a296e496d27232"
# Skips the stray "0.1" tag from before the v0.0.x releases.
UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>\d+(\.\d+)+)$"

inherit python_hatchling ptest-python-pytest

DEPENDS += "python3-hatch-vcs-native"

RDEPENDS:${PN} += "python3-codecs"
