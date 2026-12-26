SUMMARY = "reimplement libdjb"
DESCRIPTION = "libowfat is a library of general purpose APIs extracted from Dan \
Bernstein's software (libdjb), reimplemented and covered by the GNU \
General Public License Version 2 (no later versions)."
HOMEPAGE = "http://www.fefe.de/libowfat"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=8ca43cbc842c2336e835926c2166c28b"

SRC_URI = "git://github.com/gebi/libowfat;branch=master;protocol=https \
           file://0001-GNUmakefile-build-json-helper-for-the-build-host.patch \
           file://0002-GNUmakefile-Build-t.o-after-the-library.patch \
           "
SRCREV = "60da23b00a37fb2a5fff114eee5bb081d70cad62"
PV = "0.34+git"

UPSTREAM_CHECK_COMMITS = True

EXTRA_OEMAKE = "\
    DIET= \
    CC='${BUILD_CC} ${BUILD_CPPFLAGS} ${BUILD_CFLAGS} ${BUILD_LDFLAGS}' \
    CCC='${CC}' CFLAGS='${CFLAGS} -I.' CFLAGS_OPT='${CFLAGS} -I.' \
"

# The object dependency lists miss some of the generated libowfat/ headers
do_compile:prepend() {
    oe_runmake headers
}

do_install() {
    make install \
        DESTDIR=${D} \
        INCLUDEDIR=${includedir} \
        LIBDIR=${libdir} \
        MAN3DIR=${mandir}/man3
}

ALLOW_EMPTY:${PN} = True

BBCLASSEXTEND = "native nativesdk"
