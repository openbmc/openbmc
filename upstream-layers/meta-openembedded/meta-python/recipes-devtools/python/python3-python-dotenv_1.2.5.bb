SUMMARY = "Read key-value pairs from a .env file and set them as environment variables"
HOMEPAGE = "https://github.com/theskumar/python-dotenv"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=e914cdb773ae44a732b392532d88f072"
RECIPE_MAINTAINER = "Tom Geelen <t.f.g.geelen@gmail.com>"

SRC_URI[sha256sum] = "1167a9181eac99aaee333b23145ef2c9c4f616bb079738aa7f4ccd2bbcaac245"


inherit pypi python_setuptools_build_meta ptest-python-pytest

# Uncomment this line to enable all the optional features.
PACKAGECONFIG ?= ""
PACKAGECONFIG:append = "${@' cli' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''}"
PACKAGECONFIG[cli] = ",,,python3-click"

RDEPENDS:${PN}-ptest += "\
    coreutils \
    python3-sh \
"
