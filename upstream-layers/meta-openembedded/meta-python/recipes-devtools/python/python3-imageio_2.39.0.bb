SUMMARY = "Python library that provides an easy interface to read and \
write a wide range of image data, including animated images, video, \
volumetric data, and scientific formats."
SECTION = "devel/python"
LICENSE = "BSD-2-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=6c492278d46e42af592aa26d7cab1e54"

SRC_URI[sha256sum] = "964de3ec7f562f43f5bce8f8240da1bfca0b0d20f37883f2fe0fe10317ccf8c1"

inherit pypi python_setuptools_build_meta

DEPENDS += "python3-wheel-native"

RDEPENDS:${PN} = "python3-numpy python3-packaging python3-pillow"
