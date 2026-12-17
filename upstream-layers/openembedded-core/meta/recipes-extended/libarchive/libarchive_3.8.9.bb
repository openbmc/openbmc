SUMMARY = "Support for reading various archive formats"
DESCRIPTION = "C library and command-line tools for reading and writing tar, cpio, zip, ISO, and other archive formats"
HOMEPAGE = "http://www.libarchive.org/"
SECTION = "devel"
LICENSE = "BSD-2-Clause"
LIC_FILES_CHKSUM = "file://COPYING;md5=7ce08437ff7f5e24d72e666313ae4084"

DEPENDS = "e2fsprogs-native"

PACKAGECONFIG ?= "zlib bz2 xz zstd ${@bb.utils.filter('DISTRO_FEATURES', 'acl xattr', d)}"

DEPENDS_BZIP2 = "bzip2-replacement-native"
DEPENDS_BZIP2:class-target = "bzip2"

PACKAGECONFIG[acl] = "--enable-acl,--disable-acl,acl,"
PACKAGECONFIG[xattr] = "--enable-xattr,--disable-xattr,attr,"
PACKAGECONFIG[zlib] = "--with-zlib,--without-zlib,zlib,"
PACKAGECONFIG[bz2] = "--with-bz2lib,--without-bz2lib,${DEPENDS_BZIP2},"
PACKAGECONFIG[xz] = "--with-lzma,--without-lzma,xz,"
PACKAGECONFIG[openssl] = "--with-openssl,--without-openssl,openssl,"
PACKAGECONFIG[libb2] = "--with-libb2,--without-libb2,libb2,"
PACKAGECONFIG[libxml2] = "--with-xml2,--without-xml2,libxml2,"
PACKAGECONFIG[expat] = "--with-expat,--without-expat,expat,"
PACKAGECONFIG[lzo] = "--with-lzo2,--without-lzo2,lzo,"
PACKAGECONFIG[nettle] = "--with-nettle,--without-nettle,nettle,"
PACKAGECONFIG[lz4] = "--with-lz4,--without-lz4,lz4,"
PACKAGECONFIG[mbedtls] = "--with-mbedtls,--without-mbedtls,mbedtls,"
PACKAGECONFIG[zstd] = "--with-zstd,--without-zstd,zstd,"

EXTRA_OECONF += "--enable-largefile --without-iconv"

SRC_URI = "https://libarchive.org/downloads/libarchive-${PV}.tar.gz \
           file://run-ptest \
           file://0001-append_filter-Use-last-bidder-for-filter.patch \
           file://0001-test-skip-ppmd8-aes256-streaming-test-when-no-crypto.patch \
           file://0001-append_filter-Verify-that-bidder-and-filter-match.patch \
           file://0003-Remove-bidder-name.patch \
           file://0004-Convert-RPM-reader-into-a-proper-format.patch \
           file://0005-Disable-RPM-filter-auto-bidding.patch \
          "
UPSTREAM_CHECK_URI = "https://www.libarchive.org/"

SRC_URI[sha256sum] = "f5a6539059cf5e597dbeda37bfa4874b1e8dea063c8d93bf85a2b44af90a5bd4"

inherit autotools update-alternatives pkgconfig ptest

CPPFLAGS += "-I${WORKDIR}/extra-includes"

do_configure[cleandirs] += "${WORKDIR}/extra-includes"
do_configure:prepend() {
	# We just need the headers for some type constants, so no need to
	# build all of e2fsprogs for the target
	cp -R ${STAGING_INCDIR_NATIVE}/ext2fs ${WORKDIR}/extra-includes/
}

ALTERNATIVE_PRIORITY = "80"

PACKAGES =+ "bsdtar"
FILES:bsdtar = "${bindir}/bsdtar"

ALTERNATIVE:bsdtar = "tar"
ALTERNATIVE_LINK_NAME[tar] = "${base_bindir}/tar"
ALTERNATIVE_TARGET[tar] = "${bindir}/bsdtar"

PACKAGES =+ "bsdcpio"
FILES:bsdcpio = "${bindir}/bsdcpio"

ALTERNATIVE:bsdcpio = "cpio"
ALTERNATIVE_LINK_NAME[cpio] = "${base_bindir}/cpio"
ALTERNATIVE_TARGET[cpio] = "${bindir}/bsdcpio"

BBCLASSEXTEND = "native nativesdk"

do_compile_ptest() {
    oe_runmake check TESTS=
}

do_install_ptest() {
    install -d ${D}${PTEST_PATH}

    for test in libarchive_test bsdtar_test bsdcpio_test bsdcat_test bsdunzip_test; do
            ${B}/libtool --mode=install install -m 0755 ${B}/$test ${D}${PTEST_PATH}/$test
    done

    for dir in libarchive tar cpio cat unzip; do
            install -d ${D}${PTEST_PATH}/$dir/test
            cp -r ${S}/$dir/test/* ${D}${PTEST_PATH}/$dir/test/
    done

    ln -sf ${bindir}/bsdtar ${D}${PTEST_PATH}/bsdtar
    ln -sf ${bindir}/bsdcpio ${D}${PTEST_PATH}/bsdcpio
    ln -sf ${bindir}/bsdcat ${D}${PTEST_PATH}/bsdcat
    ln -sf ${bindir}/bsdunzip ${D}${PTEST_PATH}/bsdunzip
}

RDEPENDS:${PN}-ptest += "bsdtar bsdcpio"

CVE_STATUS[CVE-2026-4111] = "fixed-version: fixed since 3.8.6"
CVE_STATUS[CVE-2026-4424] = "fixed-version: fixed since 3.8.7"
CVE_STATUS[CVE-2026-4426] = "fixed-version: fixed since 3.8.7"
CVE_STATUS[CVE-2026-5121] = "fixed-version: fixed since 3.8.7"
CVE_STATUS[CVE-2026-5745] = "fixed-version: fixed since 3.8.6"
