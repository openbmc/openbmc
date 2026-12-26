SUMMARY = "Python interpreter discovery"
HOMEPAGE = "https://github.com/tox-dev/python-discovery"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=11610a9d8fd95649cf8159be12b98cb7"

PYPI_PACKAGE = "python-discovery"

SRC_URI[sha256sum] = "5d66dd004e6972687438a799fa0895b7a900c1b7324a525196f1826bf7cebb03"

inherit pypi python_hatchling ptest-python-pytest

DEPENDS += "python3-hatch-fancy-pypi-readme-native python3-hatch-vcs-native python3-python-sbom-native"

RDEPENDS:${PN} += "\
    python3-core \
    python3-logging \
    python3-platformdirs \
"

RDEPENDS:${PN}-ptest += " \
    python3-setuptools \
    python3-filelock \
    python3-vermin \
    python3-multiprocessing \
    python3-pytest-mock \
    python3-ensurepip \
    python3-venv \
    python3-xmlrpc \
"

BBCLASSEXTEND = "native nativesdk"
