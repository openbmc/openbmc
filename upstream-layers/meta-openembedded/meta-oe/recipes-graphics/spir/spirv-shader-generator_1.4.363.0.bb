SUMMARY  = "SPIRV-Cross is a tool designed for parsing and converting SPIR-V \
to other shader languages"
LICENSE  = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57"
SECTION = "graphics"

SRCREV = "f11ba9f0b21ba8fc15153d50a2a1ae31ab1cf8f7"
SRC_URI = "git://github.com/KhronosGroup/SPIRV-Cross.git;branch=main;protocol=https;tag=vulkan-sdk-${PV}"
UPSTREAM_CHECK_GITTAGREGEX = "^vulkan-sdk-(?P<pver>\d+(\.\d+)+)$"

inherit cmake pkgconfig

EXTRA_OECMAKE = "-DSPIRV_CROSS_SHARED=ON"

FILES:${PN} += "${datadir}"
