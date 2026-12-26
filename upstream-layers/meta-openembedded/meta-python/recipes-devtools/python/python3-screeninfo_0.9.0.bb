DESCRIPTION = "Fetch location and size of physical screens."
HOMEPAGE = "https://github.com/rr-/screeninfo"
SECTION = "devel/python"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE.md;md5=50534e5e9bded20e04db7cba2c3c8427"

# The PyPI package omits files for testing
# so use the GitHub source instead.
SRCREV = "843beacccb0a815cdb9fcdb6a87f3c24b9af48ea"
SRC_URI = " \
    git://github.com/rr-/screeninfo;branch=main;protocol=https;tag=${PV} \
    file://run-ptest \
"

UPSTREAM_CHECK_GITTAGREGEX = "^(?P<pver>\d+(\.\d+)+)$"

inherit python_uv_build ptest

RDEPENDS:${PN} += "\
    python3-core \
    python3-profile \
    python3-ctypes \
"

RDEPENDS:${PN}-ptest += " \
    python3-pytest \
    python3-core \
    python3-unittest \
    python3-unittest-automake-output \
"

do_install_ptest() {
    install -d ${D}${PTEST_PATH}/tests
    cp -rf ${S}/tests/* ${D}${PTEST_PATH}/tests/
    cp -f ${S}/README.md ${D}${PTEST_PATH}/
}
