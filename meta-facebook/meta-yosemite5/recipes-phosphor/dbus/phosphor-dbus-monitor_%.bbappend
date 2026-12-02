FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

inherit obmc-phosphor-systemd

SRC_URI:append = " file://wait-e1s-path"

RDEPENDS:${PN}:append = " bash yosemite5-common-functions"

SYSTEMD_OVERRIDE:${PN}:append = "\
    after-gpiopresence.conf:phosphor-dbus-monitor.service.d/after-gpiopresence.conf \
    "

do_install:append() {
    install -d ${D}${libexecdir}/${BPN}
    install -m 0755 ${UNPACKDIR}/wait-e1s-path ${D}${libexecdir}/${BPN}/
}
