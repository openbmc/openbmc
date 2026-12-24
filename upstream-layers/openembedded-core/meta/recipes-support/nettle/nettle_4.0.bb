SUMMARY = "A low level cryptographic library"
DESCRIPTION = "Nettle is a cryptographic library that is designed to fit easily in more or less any context: In crypto toolkits for object-oriented languages (C++, Python, Pike, ...), in applications like LSH or GNUPG, or even in kernel space."
HOMEPAGE = "http://www.lysator.liu.se/~nisse/nettle/"
DESCRIPTION = "It tries to solve a problem of providing a common set of \
cryptographic algorithms for higher-level applications by implementing a \
context-independent set of cryptographic algorithms"
SECTION = "libs"
LICENSE = "GPL-2.0-or-later OR LGPL-3.0-or-later"

LIC_FILES_CHKSUM = "file://COPYING.LESSERv3;md5=3000208d539ec061b899bce1d9ce9404 \
                    file://COPYINGv2;md5=b234ee4d69f5fce4486a80fdaf4a4263 \
                    file://serpent-decrypt.c;beginline=14;endline=36;md5=ca0d220bc413e1842ecc507690ce416e \
                    file://serpent-set-key.c;beginline=14;endline=36;md5=ca0d220bc413e1842ecc507690ce416e \
                    "

DEPENDS += "gmp"

SRC_URI = "${GNU_MIRROR}/${BPN}/${BP}.tar.gz \
           file://run-ptest \
           "

SRC_URI[sha256sum] = "3addbc00da01846b232fb3bc453538ea5468da43033f21bb345cb1e9073f5094"

UPSTREAM_CHECK_REGEX = "nettle-(?P<pver>\d+(\.\d+)+)\.tar"

inherit autotools ptest ptest-skip-executable multilib_header lib_package

EXTRA_OECONF = "--disable-openssl --enable-ld-version-script"
# configure checks for the OpenSSL headers even with --disable-openssl,
# so don't let native builds pick them up from the build host
CACHED_CONFIGUREVARS += "ac_cv_header_openssl_evp_h=no ac_cv_header_openssl_ec_h=no ac_cv_header_openssl_rsa_h=no"

EXTRA_OECONF:append:armv7a = "${@bb.utils.contains("TUNE_FEATURES","neon",""," --disable-arm-neon --disable-fat",d)}"
EXTRA_OECONF:append:armv7ve = "${@bb.utils.contains("TUNE_FEATURES","neon",""," --disable-arm-neon --disable-fat",d)}"

do_compile_ptest() {
        # testsuite/Makefile includes ../config.make, so it must be read from
        # inside the testsuite directory
        oe_runmake -C testsuite $(cd ${B}/testsuite && makefile-getvar Makefile TS_ALL)
}

do_install:append() {
    oe_multilib_header nettle/version.h
}

do_install_ptest() {
        install -d ${D}${PTEST_PATH}/testsuite/
        install ${B}/testsuite/*-test ${D}${PTEST_PATH}/testsuite/
        install ${S}/testsuite/*-test ${D}${PTEST_PATH}/testsuite/
        install ${S}/testsuite/*.ref ${D}${PTEST_PATH}/testsuite/
        install ${S}/testsuite/*.sig ${D}${PTEST_PATH}/testsuite/
        install ${S}/testsuite/*.msg ${D}${PTEST_PATH}/testsuite/
        install ${S}/testsuite/gold-bug.txt ${D}${PTEST_PATH}/testsuite/
        install ${S}/testsuite/sc-valgrind.sh ${D}${PTEST_PATH}/testsuite/

        # Install a symlink for dlopen-test
        ln -sr ${D}${libdir}/libnettle.so.*.* ${D}${PTEST_PATH}/libnettle.so

        # The tools tests run ./<tool> and ../examples/rsa-*
        install -d ${D}${PTEST_PATH}/tools ${D}${PTEST_PATH}/examples
        cd ${B}/tools
        for t in $(makefile-getvar Makefile TS_ALL); do
                install ${S}/tools/$t ${D}${PTEST_PATH}/tools/
        done
        for t in $(makefile-getvar Makefile TARGETS); do
                [ -e ${D}${bindir}/$t ] || bbfatal "$t is not installed in ${bindir}"
                ln -s ${bindir}/$t ${D}${PTEST_PATH}/tools/$t
        done
        install ${B}/examples/rsa-sign ${B}/examples/rsa-verify ${D}${PTEST_PATH}/examples/
}

RDEPENDS:${PN}-ptest += "${PN}-bin"

PTEST_SKIP_EXECUTABLE_BASEDIR = "${PTEST_PATH}/testsuite"
PTEST_SKIP_EXECUTABLE[sha1-huge-test] = "Long run time"
PTEST_SKIP_EXECUTABLE[symbols-test] = "Needs static libraries"

BBCLASSEXTEND = "native nativesdk"
