SUMMARY = "Read, write, repair, and transform PDFs in Python, powered by qpdf"
DESCRIPTION = "A Python library for reading and writing PDF, powered by QPDF"
HOMEPAGE = "https://github.com/pikepdf/pikepdf"
LICENSE = "MPL-2.0"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=9741c346eef56131163e13b9db1241b3"

SRC_URI[sha256sum] = "35110dac7f5eb46454de5199eb29533b334fb59f2b3cfa642870a9ba3da97f71"

SRC_URI += "file://0001-pyproject.toml-Do-not-strip.patch"

inherit pypi python_setuptools_build_meta ptest-python-pytest

# pikepdf uses the C++20 language but no C++20 named modules. CMake's module
# dependency scanning (clang-scan-deps) does not work in the cross environment,
# so turn it off. The built-in JBIG2 decoder needs crates from the network;
# without it pikepdf runs jbig2dec, as before.
export CMAKE_ARGS = "-DCMAKE_CXX_SCAN_FOR_MODULES=OFF -DPIKEPDF_RUST=OFF"


CVE_PRODUCT = "pikepdf"

DEPENDS += " \
    python3-pybind11-native \
    python3-nanobind-native \
    python3-scikit-build-core-native \
    ninja-native \
    qpdf \
"

RDEPENDS:${PN} += " \
    qpdf \
    python3-packaging \
    python3-pillow \
    python3-lxml \
    python3-jsonschema \
    python3-fonttools \
"

RDEPENDS:${PN}-ptest += " \
    python3-attrs \
    python3-hypothesis \
    python3-numpy \
    python3-pytest-cov \
    python3-pytest-timeout \
    python3-pytest-xdist \
    python3-psutil \
    python3-dateutil \
    python3-python-xmp-toolkit \
    python3-tomli \
    tzdata-core \
"

do_install_ptest:append() {
    install -m 0644 ${S}/pyproject.toml ${D}${PTEST_PATH}/
    install -m 0644 ${S}/LICENSE.txt ${D}${PTEST_PATH}/
    cp -r ${S}/third-party-licenses ${D}${PTEST_PATH}/
    install -d ${D}${PTEST_PATH}/misc
    install -m 0644 ${S}/misc/pdfa_differential.py ${D}${PTEST_PATH}/misc/
}

BBCLASSEXTEND = "native nativesdk"
