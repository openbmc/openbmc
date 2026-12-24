HOMEPAGE = "http://www.alumnit.ca/wiki/?WvDial"
DESCRIPTION = "WvDial is a program that makes it easy to connect your Linux workstation to the Internet."

LICENSE = "LGPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING.LIB;md5=55ca817ccb7d5b5b66355690e9abc605"

inherit pkgconfig

# wvstreams headers rely on C++ that clang rejects
TOOLCHAIN = "gcc"

DEPENDS = "wvstreams"
RDEPENDS:${PN} = "ppp"

SRC_URI = "https://storage.googleapis.com/google-code-archive-downloads/v2/code.google.com/${BPN}/${BP}.tar.bz2 \
           file://typo_pon.wvdial.1.patch \
           file://musl-support.patch \
          "
SRC_URI[sha256sum] = "99906d9560cbdbc97e1855e7b0a7169f1e11983be3ac539140423f09debced82"

# The code.google.com archive has no HTML listing; upstream is dead, so check
# the Debian pool instead
UPSTREAM_CHECK_URI = "https://deb.debian.org/debian/pool/main/w/wvdial/"
UPSTREAM_CHECK_REGEX = "wvdial_(?P<pver>\d+(\.\d+)+)\.orig\.tar"

COMPATIBLE_HOST:libc-musl = "null"
EXTRA_OEMAKE = ""
export WVLINK = "${LD}"

PARALLEL_MAKE = ""

do_configure() {
    sed -i 's/LDFLAGS+=-luniconf/LIBS+=-luniconf/' ${S}/Makefile
}

do_install() {
    oe_runmake prefix=${D}/usr PPPDIR=${D}/etc/ppp/peers install
}
