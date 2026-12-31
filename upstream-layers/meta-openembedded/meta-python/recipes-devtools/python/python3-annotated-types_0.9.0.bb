SUMMARY = "Reusable constraint types to use with typing.Annotated"
DESCRIPTION = ""
HOMEPAGE = ""
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=c6afb13fdc220497ee5cded1e717ed67"

SRC_URI[sha256sum] = "11f17b0eb9a5cfd57c449c85cc6e642cd0f741ed77b0f9edd66b90d1b693aeb4"

S = "${UNPACKDIR}/annotated_types-${PV}"

inherit pypi python_hatchling

RDEPENDS:${PN} = "python3-typing-extensions"

BBCLASSEXTEND = "native nativesdk"
