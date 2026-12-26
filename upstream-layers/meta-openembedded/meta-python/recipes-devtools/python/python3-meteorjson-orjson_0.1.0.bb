SUMMARY = "Makes 'import orjson' use meteorjson"
DESCRIPTION = "Installs a startup (.pth) hook that redirects every import \
of orjson to meteorjson, the patched fork of orjson, including the \
imports inside other packages."
HOMEPAGE = "https://pypi.org/project/meteorjson-orjson/"
LICENSE = "MPL-2.0"
LIC_FILES_CHKSUM = "file://_meteorjson_orjson/__init__.py;beginline=1;endline=1;md5=dac675beff0095248c84229fa957e7cd"

SRC_URI += "file://test_orjson.py"
SRC_URI[sha256sum] = "b43973a9496bf1c36de33bd3a065e1031f2fc6e3c6779024d774e8c3ba02a652"

PYPI_PACKAGE = "meteorjson_orjson"

inherit pypi python_uv_build ptest-python-pytest

do_install_ptest:append() {
    install -m 0644 ${UNPACKDIR}/test_orjson.py ${D}${PTEST_PATH}/
}

FILES:${PN} += "${PYTHON_SITEPACKAGES_DIR}/meteorjson_orjson_startup.*"

RDEPENDS:${PN} += "python3-meteorjson"
