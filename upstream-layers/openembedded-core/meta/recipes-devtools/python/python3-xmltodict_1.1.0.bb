SUMMARY = "Makes working with XML feel like you are working with JSON"
HOMEPAGE = "https://github.com/martinblech/xmltodict"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=01441d50dc74476db58a41ac10cb9fa2"

SRC_URI[sha256sum] = "5e4286de30b4379722733b782c6e2aa9f18aa5194abef49cd2c11e7f65246a35"

CVE_PRODUCT = "xmltodict:xmltodict"

BBCLASSEXTEND = "native nativesdk"

inherit pypi python_setuptools_build_meta ptest-python-pytest

RDEPENDS:${PN} += " \
	python3-core \
	python3-xml \
	python3-io \
"

