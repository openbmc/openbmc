FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

inherit obmc-phosphor-utils
inherit systemd

SERVICE_LIST = "assert-post-end.service \
                assert-power-good-drop.service \
                bind-apml-driver.service \
                deassert-post-end.service \
                deassert-power-good-drop.service \
                multi-gpios-sys-init.service \
                power-rail-assert-log@.service \
                power-rail-deassert-log@.service \
                dimm-power-fault-logger@.service \
                hpm-power-fault@.service \
                thermal-event-logger@.service \
                fan-pg-event-logger@.service \
                rescan-fru-device@.service \
                amc-boot-failure-logger@.service \
                rmc-main-power-event@.service \
                "

SERVICE_FILE_FMT = "file://{0}"

SRC_URI += " \
    file://assert-post-end.conf \
    file://assert-power-good-drop \
    file://bind-apml-driver \
    file://deassert-power-good-drop \
    file://multi-gpios-sys-init \
    file://plat-phosphor-multi-gpio-monitor.json \
    file://power-rail-event-logger \
    file://phosphor-multi-gpio-monitor.conf \
    file://dimm-power-fault-logger \
    file://hpm-power-fault \
    file://thermal-event-logger \
    file://fan-pg-event-logger \
    file://rescan-fru-device \
    file://amc-boot-failure-logger \
    file://rmc-main-power-event \
    ${@compose_list(d, 'SERVICE_FILE_FMT', 'SERVICE_LIST')} \
    "

RDEPENDS:${PN}:append = " bash"

FILES:${PN} += "${systemd_system_unitdir}/*"

SYSTEMD_SERVICE:${PN} += "${SERVICE_LIST}"

do_install:append() {
    install -d ${D}${datadir}/phosphor-gpio-monitor
    install -m 0644 ${UNPACKDIR}/plat-phosphor-multi-gpio-monitor.json \
                    ${D}${datadir}/phosphor-gpio-monitor/phosphor-multi-gpio-monitor.json

    install -d ${D}${systemd_system_unitdir}
    for s in ${SERVICE_LIST}
    do
        install -m 0644 ${UNPACKDIR}/${s} ${D}${systemd_system_unitdir}/${s}
    done

    install -d ${D}${libexecdir}/${BPN}
    install -d ${D}${systemd_system_unitdir}/assert-post-end.service.d
    install -m 0644 ${UNPACKDIR}/assert-post-end.conf \
        ${D}${systemd_system_unitdir}/assert-post-end.service.d/assert-post-end.conf
    install -m 0755 ${UNPACKDIR}/assert-power-good-drop ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/bind-apml-driver ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/deassert-power-good-drop ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/multi-gpios-sys-init ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/power-rail-event-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/dimm-power-fault-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/hpm-power-fault ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/thermal-event-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/fan-pg-event-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/rescan-fru-device ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/amc-boot-failure-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/rmc-main-power-event ${D}${libexecdir}/${BPN}/

    install -d ${D}${systemd_system_unitdir}/phosphor-multi-gpio-monitor.service.d
    install -m 0644 ${UNPACKDIR}/phosphor-multi-gpio-monitor.conf \
        ${D}${systemd_system_unitdir}/phosphor-multi-gpio-monitor.service.d/phosphor-multi-gpio-monitor.conf
}
