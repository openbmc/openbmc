SUMMARY = "Pure Python 7-zip library"
HOMEPAGE = "https://py7zr.readthedocs.io/en/latest/"
LICENSE = "LGPL-2.1-or-later"
SECTION = "devel/python"
LIC_FILES_CHKSUM = "file://LICENSE;md5=4fbd65380cdd255951079008b364516c"

SRC_URI = "git://github.com/miurahr/py7zr.git;branch=master;protocol=https;tag=v${PV} \
           file://run-ptest \
           "
SRCREV = "a30cd1c90d91d76e03e27911ba96d907acf29747"

UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>\d+(\.\d+)+)$"

CVE_PRODUCT = "py7zr"

inherit python_setuptools_build_meta ptest-python-pytest

DEPENDS += "\
    python3-setuptools-scm-native \
    python3-toml-native \
    python3-wheel-native \
    python3-coherent-licensed-native \
"

RDEPENDS:${PN} += "\
    python3-pycryptodome \
    python3-multivolumefile \
    python3-pybcj \
    python3-inflate64 \
    python3-pyppmd \
    python3-brotli \
    python3-multiprocessing \
    python3-datetime \
    python3-core \
    python3-threading \
"

RDEPENDS:${PN}-ptest += "\
    python3-compile \
    python3-psutil \
    python3-py-cpuinfo \
    python3-pytest-benchmark \
    python3-pytest-httpserver \
    python3-pytest-timeout \
    python3-requests \
    python3-texttable \
"

do_install_ptest:append() {
    # The liblzma binaries of other architectures are only test input. Pack
    # them so that they are not stripped, checked or taken as shared libraries.
    tar -C ${D}${PTEST_PATH}/tests/data --sort=name --mtime=@${SOURCE_DATE_EPOCH} \
        --owner=0 --group=0 --numeric-owner -cf ${D}${PTEST_PATH}/tests/data/lib.tar lib
    rm -r ${D}${PTEST_PATH}/tests/data/lib
}
