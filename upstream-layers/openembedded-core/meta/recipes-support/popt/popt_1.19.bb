SUMMARY = "Library for parsing command line options"
DESCRIPTION = "Popt is a C library for parsing command line parameters. Popt was heavily influenced by the getopt() and getopt_long() functions, but it improves on them by allowing more powerful argument expansion. Popt can parse arbitrary argv[] style arrays and automatically set variables based on command line arguments."
HOMEPAGE = "https://www.rpm.org/"
SECTION = "libs"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://COPYING;md5=e0206ac9471d06667e076212db20c5f4"

DEPENDS = "virtual/libiconv"

SRC_URI = "https://ftp.osuosl.org/pub/rpm/popt/releases/popt-1.x/${BP}.tar.gz \
           file://run-ptest \
           file://CVE-2026-18743.patch \
           file://CVE-2026-18739.patch \
           file://CVE-2026-18839-01.patch \
           file://CVE-2026-18839-02.patch \
           file://0001-Fix-test-output-format.patch \
           file://0001-libpopt.vers-Do-not-export-_init-and-_fini.patch \
           "
SRC_URI[sha256sum] = "c25a4838fc8e4c1c8aacb8bd620edb3084a3d63bf8987fdad3ca2758c63240f9"

inherit autotools gettext ptest

RDEPENDS:${PN}-ptest += "bash"

do_compile_ptest() {
    sed 's#lt-test1#test1#g' ${S}/tests/testit.sh > ${B}/tests/testit.sh
}

do_install_ptest() {
    for f in test1 test2 tdict test3 test4-1 test4-2 test4-3 test4-4 tstuff testit.sh test-poptrc; do
        ${B}/libtool --mode=install install ${B}/tests/$f ${D}/${PTEST_PATH}
    done
    install -d ${D}/${PTEST_PATH}/test3-data
    install ${S}/tests/test3-data/* ${D}/${PTEST_PATH}/test3-data
}

BBCLASSEXTEND = "native nativesdk"
