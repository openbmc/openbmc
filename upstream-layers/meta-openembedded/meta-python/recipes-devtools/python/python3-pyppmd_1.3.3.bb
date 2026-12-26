SUMMARY = "PPMd compression/decompression library"
HOMEPAGE = "https://pyppmd.readthedocs.io/en/latest/"
LICENSE = "LGPL-2.1-or-later"
SECTION = "devel/python"
LIC_FILES_CHKSUM = "file://LICENSE;md5=4fbd65380cdd255951079008b364516c"

inherit pypi python_setuptools_build_meta ptest

SRC_URI[sha256sum] = "c988577567e013445d32e1beeb4b9713bace51a418a7596d353ed139c906b18c"

SRC_URI += " \
    file://run-ptest \
"

DEPENDS += " \
    python3-setuptools-scm-native \
    python3-toml-native \
    python3-wheel-native \
"

RDEPENDS:${PN} += "\
    python3-email \
    python3-importlib-metadata \
"

RDEPENDS:${PN}-ptest += " \
    python3-pytest \
    python3-pytest-benchmark \
    python3-core \
    python3-crypt \
    python3-datetime \
    python3-hypothesis \
    python3-unittest \
    python3-unittest-automake-output \
    python3-resource \
"

do_install_ptest() {
    install -d ${D}${PTEST_PATH}/tests
    cp -rf ${S}/tests/* ${D}${PTEST_PATH}/tests/
    install -D -m 0644 ${S}/utils/run_isolated_tests.py ${D}${PTEST_PATH}/utils/run_isolated_tests.py
}
