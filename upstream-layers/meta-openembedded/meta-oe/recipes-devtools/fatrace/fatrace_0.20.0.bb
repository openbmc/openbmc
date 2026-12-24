SUMMARY = "Report file access events, with the process that caused them"
DESCRIPTION = "fatrace reports file access events from all running processes, \
using fanotify."
HOMEPAGE = "https://github.com/martinpitt/fatrace"

LICENSE = "GPL-3.0-or-later"
LIC_FILES_CHKSUM = "file://COPYING;md5=d32239bcb673463ab874e80d47fae504"

SRC_URI = "git://github.com/martinpitt/fatrace;protocol=https;branch=main;tag=${PV} \
           file://0001-Fix-build-with-musl.patch \
           "
SRCREV = "793b81894ee442d5b1c8fdeb1270ecd4e41b32c4"

do_install() {
	oe_runmake 'PREFIX=${prefix}' 'DESTDIR=${D}' install
}

PACKAGE_BEFORE_PN = "power-usage-report"
RDEPENDS:power-usage-report += "${PN} powertop python3-core"
FILES:power-usage-report = "${sbindir}/power-usage-report"
