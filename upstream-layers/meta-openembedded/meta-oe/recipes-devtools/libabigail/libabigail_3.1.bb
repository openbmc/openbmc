SUMMARY = "The ABI Generic Analysis and Instrumentation Library"
HOMEPAGE = "https://sourceware.org/libabigail/"

LICENSE = "Apache-2.0 WITH LLVM-exception"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=0bcd48c3bdfef0c9d9fd17726e4b7dab"

SRC_URI = "https://mirrors.kernel.org/sourceware/${BPN}/${BP}.tar.xz \
           file://0002-configure-Use-pkg-config-cflags-for-elfutils-header-.patch \
           "
SRC_URI[sha256sum] = "90486c23e5e46135340435bcdbd1d8a8a1a92c1a86c234f6fd109d48c62d4048"

DEPENDS = "elfutils libxml2 xxhash"
DEPENDS:append:libc-musl = " argp-standalone fts"

inherit autotools pkgconfig lib_package

BBCLASSEXTEND = "native nativesdk"
