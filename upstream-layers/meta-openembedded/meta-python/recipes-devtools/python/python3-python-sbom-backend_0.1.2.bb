SUMMARY = "PEP 517 build backend wrapper that adds a PEP 770 SBOM to wheels"
DESCRIPTION = "Wraps an existing Python build backend (hatchling, flit, \
setuptools, ...) and lets python-sbom write a CycloneDX SBOM into each \
wheel it builds."
HOMEPAGE = "https://github.com/tox-dev/python-sbom"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=11610a9d8fd95649cf8159be12b98cb7"

SRC_URI[sha256sum] = "2c84213b403651550fe36053b90ef825346d20d69f93f56e835950b824bf13e4"

inherit pypi python_flit_core

# The wrapped build_wheel/build_sdist hooks import python_sbom.backend
RDEPENDS:${PN} += " \
    python3-core \
    python3-python-sbom \
    python3-tomllib \
"

BBCLASSEXTEND = "native nativesdk"
