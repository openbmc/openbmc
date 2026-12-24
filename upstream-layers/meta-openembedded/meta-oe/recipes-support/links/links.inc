DESCRIPTION = "Links is graphics and text mode WWW \
browser, similar to Lynx."
HOMEPAGE = "http://links.twibright.com/"
SECTION = "console/network"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=b0c80473f97008e42e29a9f80fcc55ff"
DEPENDS = "jpeg libpng flex openssl zlib"

SRC_URI = "https://links.twibright.com/download/links-${PV}.tar.bz2 \
           file://ac-prog-cxx.patch \
           file://0001-Adjust-for-c23-prototype-for-strchr.patch \
"

PACKAGECONFIG ??= ""
PACKAGECONFIG[bzip2] = "--with-bzip2,--without-bzip2,bzip2"
PACKAGECONFIG[lzma] = "--with-lzma,--without-lzma,xz"

CVE_PRODUCT = "twibright_labs:links twibright:links links:links"

inherit autotools pkgconfig
