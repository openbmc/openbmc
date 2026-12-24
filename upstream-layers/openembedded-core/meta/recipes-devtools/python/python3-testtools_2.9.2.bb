SUMMARY = "Extensions to the Python standard library unit testing framework"
HOMEPAGE = "https://pypi.org/project/testtools/"
SECTION = "devel/python"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=d6fd7d57d2bdc8678de824fb404cb1a4"

DEPENDS += "python3-hatch-vcs-native"

inherit pypi python_hatchling

SRC_URI[sha256sum] = "64f35fc503ac0e51310e0be9f4336533d26e375f343fda39da72c62d4b9ddb6e"

RDEPENDS:${PN} += "\
    python3-compression \
    python3-doctest \
    python3-json \
    "

BBCLASSEXTEND = "native nativesdk"
