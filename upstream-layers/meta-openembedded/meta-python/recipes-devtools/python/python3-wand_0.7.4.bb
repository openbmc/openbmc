SUMMARY = "Ctypes-based simple MagickWand API binding for Python"
HOMEPAGE = "https://docs.wand-py.org/"
LICENSE = "MIT"
SECTION = "devel/python"
LIC_FILES_CHKSUM = "file://LICENSE;md5=2a2b05e6331064556e971cfa0efca0bf"

SRC_URI += "file://run-ptest"
SRC_URI += "file://0001-api-Fall-back-to-the-ImageMagick-7-sonames-on-Linux.patch"

SRC_URI[sha256sum] = "97de7565a8c37a89829925092af74d7b39ed18c098455db82ba58573a50422b1"

inherit pypi python_setuptools_build_meta ptest


FILES:${PN}-doc += "${datadir}/README.rst"

RDEPENDS:${PN} += " \
    imagemagick \
    python3-ctypes \
"

RDEPENDS:${PN}-ptest += " \
    python3-pytest \
    python3-core \
    python3-datetime \
    python3-numbers \
    python3-unittest \
    python3-unittest-automake-output \
"

do_install_ptest() {
    install -d ${D}${PTEST_PATH}/tests
    cp -rf ${S}/tests/* ${D}${PTEST_PATH}/tests/
    cp -f ${S}/pyproject.toml ${D}${PTEST_PATH}/
}

BBCLASSEXTEND = "native nativesdk"
