SUMMARY = "Cryptographic library for Python"
DESCRIPTION = "PyCryptodome is a self-contained Python package of low-level\
 cryptographic primitives."
HOMEPAGE = "http://www.pycryptodome.org"
LICENSE = "BSD-2-Clause AND Unlicense AND (Apache-2.0 OR ISC OR MIT)"
LIC_FILES_CHKSUM = "file://LICENSE.rst;md5=a514b4a7ad24677ae50f3becb03404e3 \
                    file://src/mldsa-native/LICENSE;md5=57d860d354e65e10bbeba94c134183ec \
                    file://src/mlkem-native/LICENSE;md5=dbb448df1f0e5005fc53ae44fbac578e \
                   "

inherit pypi

RDEPENDS:${PN} += " \
    python3-cffi \
    python3-ctypes \
    python3-io \
    python3-math \
"

RDEPENDS:${PN}-tests += " \
    python3-unittest \
"

PACKAGES =+ "${PN}-tests"

FILES:${PN}-tests = " \
    ${PYTHON_SITEPACKAGES_DIR}/Crypto/SelfTest/ \
    ${PYTHON_SITEPACKAGES_DIR}/Crypto/SelfTest/__pycache__/ \
"

BBCLASSEXTEND = "native nativesdk"
inherit python_setuptools_build_meta

SRC_URI[sha256sum] = "64bca4827d2cd3aa068645da98195797283b0ff5a1a4171576539bb537ccda55"

CVE_PRODUCT = "pycryptodome:pycryptodome"
