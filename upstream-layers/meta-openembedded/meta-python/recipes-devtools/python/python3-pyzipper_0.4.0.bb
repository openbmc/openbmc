SUMMARY = "Replacement for zipfile that reads and writes AES encrypted zip files"
DESCRIPTION = "pyzipper is a fork of the zipfile module that can also read and write zip files with WinZip AES encryption."
HOMEPAGE = "https://github.com/danifus/pyzipper"
LICENSE = "MIT AND Python-2.0.1"
LIC_FILES_CHKSUM = "\
    file://LICENSE;md5=071d2ac98270ded0aaee727c1d18f679 \
    file://LICENSE.python;md5=c30da0578af74ac67958624d4efc9ad3 \
"

# The PyPI sdist lacks the tests.
SRC_URI = "\
    git://github.com/danifus/pyzipper.git;protocol=https;branch=master;tag=v${PV} \
    file://0001-Use-pycryptodome-instead-of-pycryptodomex.patch \
    file://0002-pyproject.toml-only-package-pyzipper.patch \
    file://run-ptest \
"
SRCREV = "a814388f5a8a7b172ee2e2ca668fc33c7516e6bc"

inherit python_setuptools_build_meta ptest-python-pytest

PTEST_PYTEST_DIR = "test"

RDEPENDS:${PN} += "\
    python3-compression \
    python3-pycryptodome \
    python3-shell \
    python3-threading \
"
RDEPENDS:${PN}-ptest += "python3-modules"
