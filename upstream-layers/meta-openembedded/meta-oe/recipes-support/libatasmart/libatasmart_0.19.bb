SUMMARY = "ATA S.M.A.R.T. Reading and Parsing Library"
LICENSE = "LGPL-2.1-only"
LIC_FILES_CHKSUM = "file://LGPL;md5=2d5025d4aa3495befef8f17206a5b0a1"

DEPENDS = "udev"

SRC_URI = "http://0pointer.de/public/${BP}.tar.xz \
           file://0001-Makefile.am-add-CFLAGS-and-LDFLAGS-definiton.patch \
"
SRC_URI[sha256sum] = "61f0ea345f63d28ab2ff0dc352c22271661b66bf09642db3a4049ac9dbdb0f8d"

# Upstream defunct: 0.19 (2012) is the last release. git.0pointer.net no longer
# serves the repo and the 0pointer.de/public/ listing returns 403, so there is
# nothing to check against.
UPSTREAM_VERSION_UNKNOWN = True

inherit autotools lib_package pkgconfig

do_install:append() {
    sed -i -e s://:/:g -e 's:=${libdir}/libudev.la:-ludev:g' ${D}${libdir}/libatasmart.la
}

PACKAGES =+ "${PN}-dev-vala"
FILES:${PN}-dev-vala = "${datadir}/vala"
