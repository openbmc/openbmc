SUMMARY = "Generate ATOM and RSS feeds in Python"
DESCRIPTION = "feedgen produces web feeds in both ATOM and RSS format, with \
an extension API, including the podcast extension."
HOMEPAGE = "https://github.com/lkiesow/python-feedgen"
LICENSE = "BSD-2-Clause OR LGPL-3.0-or-later"
LIC_FILES_CHKSUM = "file://license.bsd;md5=3628f96d4fc9f9324229327fc88c5ebc \
                    file://license.lgpl;md5=e6a600fd5e1d9cbde2d983680233ad02 \
                    "

SRC_URI[sha256sum] = "d9bd51c3b5e956a2a52998c3708c4d2c729f2fcc311188e1e5d3b9726393546a"

inherit pypi setuptools3

RDEPENDS:${PN} += "python3-dateutil python3-lxml"

BBCLASSEXTEND = "native nativesdk"
