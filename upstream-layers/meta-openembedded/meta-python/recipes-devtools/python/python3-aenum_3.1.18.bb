SUMMARY = "Advanced Enumerations library"
HOMEPAGE = "https://pypi.org/project/aenum/"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://aenum/LICENSE;md5=c6a85477543f8b8591b9c1f82abebbe9"

SRC_URI[sha256sum] = "e02e12ea6606b5ff0a92a872933f4c22e9c0f51a43c436e97ae0eca3ee51c2c5"

inherit pypi setuptools3

RDEPENDS:${PN} += "\
	python3-pprint \
"

BBCLASSEXTEND = "native nativesdk"
