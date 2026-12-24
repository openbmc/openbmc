SUMMARY = "PEP 517 build backend wrapper that adds a PEP 770 SBOM to wheels"
DESCRIPTION = "Wraps an existing Python build backend (hatchling, flit, \
setuptools, ...) and lets python-sbom write a CycloneDX SBOM into each \
wheel it builds."
HOMEPAGE = "https://github.com/tox-dev/python-sbom"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=11610a9d8fd95649cf8159be12b98cb7"

SRC_URI[sha256sum] = "d25108fe223a90102d039c10712698ce768edda94432db2d1dbf0f4e140bec49"

inherit pypi python_uv_build

# The wrapped build_wheel/build_sdist hooks import python_sbom.backend
RDEPENDS:${PN} += " \
    python3-core \
    python3-python-sbom \
    python3-tomllib \
"

BBCLASSEXTEND = "native nativesdk"
