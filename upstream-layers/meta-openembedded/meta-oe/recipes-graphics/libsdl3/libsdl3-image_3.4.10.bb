SUMMARY = "Simple DirectMedia Layer image library v2"
SECTION = "libs"

LICENSE = "Zlib"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=df8f4d887d3997f6e9cf81bb7f43dbf7"

DEPENDS = "tiff zlib libpng jpeg libsdl3 libwebp libjxl"

SRC_URI = "git://github.com/libsdl-org/SDL_image.git;protocol=https;branch=release-3.4.x;tag=release-${PV}"
SRCREV = "9c8724d8d375b5576571ab1da7dd4ae384406308"

UPSTREAM_CHECK_GITTAGREGEX = "^release-(?P<pver>\d+(\.\d+)+)$"

EXTRA_OECMAKE += "-DSDLIMAGE_JXL=ON"

PACKAGECONFIG ?= ""
PACKAGECONFIG[av1] = "-DSDLIMAGE_AVIF=ON,-DSDLIMAGE_AVIF=OFF,libavif"

inherit cmake pkgconfig dlopen-rdepends

FILES:${PN} += "${datadir}/licenses"
