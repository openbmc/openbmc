DESCRIPTION = "Python library for the snappy compression library from Google"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=b3090152f53ee19f6a7b64b1a36384fb"

SRC_URI[sha256sum] = "40216c1badfb2d38ac781ecb162a1d0ec40f8ee9747e610bcfefdfa79486cee3"

inherit pypi setuptools3

PYPI_PACKAGE = "python-snappy"

# setup.py lists cramjam in setup_requires
DEPENDS += "python3-cramjam-native"

RDEPENDS:${PN} += "python3-cramjam"
