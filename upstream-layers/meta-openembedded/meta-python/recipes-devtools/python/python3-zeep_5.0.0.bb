SUMMARY = "A Python SOAP client"
DESCRIPTION = "A Python SOAP client"
HOMEPAGE = "https://github.com/mvantellingen/python-zeep"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=23356a26b06086844496d9e634f58ae5"

SRC_URI[sha256sum] = "d8b0a97861dd59b1dc31c58b82a500b07a584e82f7668d5955d995f2527bc5b3"

inherit pypi python_setuptools_build_meta

DEPENDS += "python3-wheel-native"

RDEPENDS:${PN} += "\
    python3-attrs \
    python3-lxml \
    python3-platformdirs \
    python3-requests \
    python3-requests-file \
    python3-requests-toolbelt \
    python3-isodate \
"
