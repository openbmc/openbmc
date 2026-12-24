SUMMARY = "Template engine for PHP"
DESCRIPTION = "\
    Smarty facilitates the separation of presentation (HTML/CSS) from \
    application logic. This implies that PHP code is application logic, and is \
    separated from the presentation. \
"
HOMEPAGE = "https://smarty-php.github.io/smarty/"
BUGTRACKER = "https://github.com/smarty-php/smarty/issues"

LICENSE = "GPL-3.0-only"
LIC_FILES_CHKSUM = "file://LICENSE;md5=2c0f216b2120ffc367e20f2b56df51b3"

SRC_URI = "git://github.com/smarty-php/smarty.git;protocol=https;branch=master;tag=v${PV}"

SRCREV = "9ec3f10379582ca3623859c64f99ff978a49fa96"


INHIBIT_DEFAULT_DEPS = True

# `make clean` removes files, they can't be rebuild with `make all`
CLEANBROKEN = True

do_configure[noexec] = True
do_compile[noexec] = True

do_install() {
        install -d ${D}${datadir}/php/smarty3/libs/
        install -m 0644 ${S}/libs/*.php ${D}${datadir}/php/smarty3/libs/

        install -d ${D}${datadir}/php/smarty3/src/
        cp -rf ${S}/src/* ${D}${datadir}/php/smarty3/src/
}
FILES:${PN} += "${datadir}/php/smarty3/"

RDEPENDS:${PN} = "php"

CVE_PRODUCT = "smarty:smarty smarty-php:smarty"
CVE_STATUS[CVE-2026-82531] = "fixed-version: fixed in v5.8.5"
