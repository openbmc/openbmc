DESCRIPTION = "Human friendly output for text interfaces using Python"
HOMEPAGE = "https://humanfriendly.readthedocs.io/"
SECTION = "devel/python"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=5d178009f806c2bdd498a19be0013a7a"

PYPI_PACKAGE = "humanfriendly"

SRC_URI[sha256sum] = "d3bb27038cff25c78e64cf09b3cd55bc7016f30f8e255d11022cc5883af17784"

inherit pypi setuptools3

RDEPENDS:${PN}:append:class-target = " \
    python3-datetime \
    python3-fcntl \
    python3-io \
    python3-logging \
    python3-math \
    python3-numbers \
    python3-shell \
    python3-stringold \
"

BBCLASSEXTEND = "native nativesdk"
