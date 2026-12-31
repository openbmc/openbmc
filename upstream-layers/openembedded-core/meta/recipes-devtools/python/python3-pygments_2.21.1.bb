SUMMARY = "Pygments is a syntax highlighting package written in Python."
DESCRIPTION = "Pygments is a syntax highlighting package written in Python."
HOMEPAGE = "http://pygments.org/"
LICENSE = "BSD-2-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=36a13c90514e2899f1eba7f41c3ee592"

inherit python_hatchling
SRC_URI[sha256sum] = "53c6f74de0141a082ac434e208b3f467b4698804b75b40e5e1570f331b04243d"

RDEPENDS:${PN} += "python3-html"

inherit pypi

BBCLASSEXTEND = "native nativesdk"

