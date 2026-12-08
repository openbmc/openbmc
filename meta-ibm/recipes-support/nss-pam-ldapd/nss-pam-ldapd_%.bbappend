FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

SRC_URI:append = " file://start-limit.conf"

do_install:append() {
    install -d ${D}${systemd_system_unitdir}/nslcd.service.d
    install -m 0644 ${UNPACKDIR}/start-limit.conf ${D}${systemd_system_unitdir}/nslcd.service.d/start-limit.conf
}

FILES:${PN} += "${systemd_system_unitdir}/nslcd.service.d/start-limit.conf"
