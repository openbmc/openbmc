SUMMARY = "A Python Parser"
HOMEPAGE = "https://github.com/davidhalter/parso"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=cbaa2675b2424d771451332a7a69503f"


SRC_URI[sha256sum] = "8cc31cc3fce25a75343bfa1bbb4037700fb9f695a6c4c3032b3cc4a53d1b996c"

CVE_PRODUCT = "parso"

inherit setuptools3 pypi

RDEPENDS:${PN} = " \
	python3-crypt \
	python3-difflib \
	python3-logging \
"
