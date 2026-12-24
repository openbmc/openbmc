SUMMARY = "Gammu bindings for Python"
DESCRIPTION = "Python bindings for the Gammu library."
HOMEPAGE = "https://wammu.eu/python-gammu/"
BUGRACKER = "https://github.com/gammu/python-gammu/issues"
LICENSE = "GPL-2.0-or-later"
LIC_FILES_CHKSUM = "file://COPYING;md5=b234ee4d69f5fce4486a80fdaf4a4263"

PYPI_PACKAGE = "python-gammu"
PYPI_PACKAGE_SDIST = "python_gammu"

inherit pypi python_setuptools_build_meta pkgconfig

SRC_URI += ""
SRC_URI[sha256sum] = "43a3af154e9d06b5617e9ecdfa14cf5e1d399043822f8b385244b45c11851b13"

DEPENDS += "gammu python3-packaging-native"

RDEPENDS:${PN} += "python3-asyncio python3-core python3-threading"

RRECOMMENDS:${PN} += "gammu"
