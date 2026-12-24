SUMMARY = "a lightweight template library"
HOMEPAGE = "https://github.com/akornatskyy/wheezy.template"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=fa10554c46b94944529c6a886cf85631"

SRC_URI[sha256sum] = "4317471c0cb41a400874e05cd1cc5cf20c202408a5526a9a1adc333603c2cacc"

inherit pypi python_setuptools_build_meta

DEPENDS += "python3-wheel-native"

BBCLASSEXTEND = "native"
