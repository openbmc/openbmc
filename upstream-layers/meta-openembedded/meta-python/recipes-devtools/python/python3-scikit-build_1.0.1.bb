SUMMARY = "Improved build system generator for Python C/C++/Fortran/Cython extensions"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=7c96d2b08b3cec6d3c67fb864d1fd8cc"

DEPENDS = "python3-hatch-vcs-native python3-hatch-fancy-pypi-readme-native"

inherit pypi python_hatchling

SRC_URI[sha256sum] = "5c89d4ee1ee66af27b4a97b1abc302e773923d2e2ff44287074135d3e617e438"

RDEPENDS:${PN} = " \
    python3-distro \
    python3-packaging \
    python3-setuptools \
    python3-typing-extensions \
    python3-wheel \
    cmake \
    python3-scikit-build-core \
"

BBCLASSEXTEND = "native nativesdk"
