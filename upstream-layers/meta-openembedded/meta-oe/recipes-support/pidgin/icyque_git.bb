SUMMARY = "WIM Protocol plugin for ICQ for Adium, Pidgin, Miranda and Telepathy IM Framework"
SECTION = "webos/services"
LICENSE = "GPL-3.0-only"
LIC_FILES_CHKSUM = "file://LICENSE;md5=1ebbd3e34237af26da5dc08a4e440464"

DEPENDS = "pidgin json-glib"

PV = "0.1+git"

inherit pkgconfig

SRC_URI = "git://github.com/EionRobb/icyque;branch=master;protocol=https"
SRCREV = "4d52dbec871b1857653335c0c4173f51806e6b72"

# Upstream repo does not tag
UPSTREAM_CHECK_COMMITS = True


do_compile() {
    oe_runmake;
}

do_install() {
    oe_runmake DESTDIR="${D}" install;
}

FILES:${PN} += " \
    ${libdir} \
"
