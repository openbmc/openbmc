SUMMARY = "XFont2: X Font rasterisation library"

DESCRIPTION = "libXfont2 provides various services for X servers, most \
notably font selection and rasterisation (through external libraries \
such as freetype)."

require xorg-lib-common.inc

LICENSE = "BSD-2-Clause AND BSD-4-Clause-UC AND MIT"
LIC_FILES_CHKSUM = "file://COPYING;md5=26bd56a601ea26e1f38a72471dbfa561"

DEPENDS += "freetype xtrans xorgproto libfontenc zlib"

XORG_PN = "libXfont2"

BBCLASSEXTEND = "native"

SRC_URI[sha256sum] = "cef1f4ad9cd69f439bb1ac484bdc8f9d7f8e70215b92d8ca86b96e31513e5f9c"

PACKAGECONFIG ??= "${@bb.utils.filter('DISTRO_FEATURES', 'ipv6', d)}"
PACKAGECONFIG[ipv6] = "--enable-ipv6,--disable-ipv6,"

CVE_PRODUCT = "libxfont libxfont2"

CVE_STATUS[CVE-2026-44950] = "fixed-version: fixed since v2.0.9"
CVE_STATUS[CVE-2026-59679] = "fixed-version: fixed since v2.0.9"
