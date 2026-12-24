SUMMARY = "Resolve JSON Pointers in Python"
HOMEPAGE = "https://github.com/stefankoegl/python-json-pointer"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=32b15c843b7a329130f4e266a281ebb3"

inherit pypi ptest python_setuptools_build_meta

SRC_URI[sha256sum] = "7a3dcc11b64053eaa9c549e85e413f8d40a075215f793a331bed9182a14251ae"

SRC_URI += " \
	file://run-ptest \
"

do_install_ptest() {
	install -m 0644 ${S}/tests.py ${D}${PTEST_PATH}/
	install -d ${D}${PTEST_PATH}/bin
	install -m 0755 ${S}/bin/jsonpointer ${D}${PTEST_PATH}/bin/
	install -d ${D}${PTEST_PATH}/doc
	install -m 0644 ${S}/doc/*.rst ${D}${PTEST_PATH}/doc/
}

RDEPENDS:${PN} += " \
    python3-json \
"

RDEPENDS:${PN}-ptest += " \
	python3-doctest \
	python3-unittest \
	python3-unittest-automake-output \
"

BBCLASSEXTEND = "native nativesdk"
