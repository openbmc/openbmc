SUMMARY = "An autocompletion tool for Python that can be used for text editors."
HOMEPAGE = "https://github.com/davidhalter/jedi"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=5ed06eebfcb244cd66ebf6cef9c23ab4"


SRC_URI[sha256sum] = "51e9459f2384f89b4e5cf3da17f542bfaf83ff33291ff06ef675afdcbf2a8301"

RDEPENDS:${PN} = " \
	python3-parso \
	python3-core \
	python3-compression \
	python3-pydoc \
	python3-compile \
	python3-json \
"

inherit setuptools3 pypi
