SUMMARY = "A fast and thorough lazy object proxy"
HOMEPAGE = "https://python-lazy-object-proxy.readthedocs.io/"
LICENSE = "BSD-2-Clause"
SECTION = "devel/python"
LIC_FILES_CHKSUM = "file://LICENSE;md5=1d907de309286ace60c424a81666867d"

DEPENDS += "python3-setuptools-scm-native"

SRC_URI[sha256sum] = "e92e2ab8b239fba9aea66daed97ac2c0c6eeba237329032f1320c0cc2ad12714"

inherit pypi python_setuptools_build_meta

do_install:append() {
	# contain moddate, makes is non-reproducible
	rm -f ${D}${PYTHON_SITEPACKAGES_DIR}/lazy_object_proxy/__pycache__/*.cpython-*.pyc
}
