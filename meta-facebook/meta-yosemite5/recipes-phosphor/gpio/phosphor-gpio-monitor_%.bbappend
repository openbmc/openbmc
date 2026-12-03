FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

inherit systemd

SRC_URI += "file://phosphor-multi-gpio-monitor.json \
            file://phosphor-multi-gpio-monitor-evt.json \
            file://phosphor-multi-gpio-monitor-t22.json \
            file://reset_btn \
            file://reset_btn@.service \
            file://multi-gpios-sys-init \
            file://multi-gpios-sys-init.service \
            file://assert-post-end.service \
            file://deassert-post-end.service \
            file://assert-power-good-drop \
            file://assert-power-good-drop.service \
            file://deassert-power-good-drop \
            file://deassert-power-good-drop.service \
            file://gpio_bypass \
            file://gpio_bypass@.service \
            file://thermal-event-logger \
            file://thermal-assert-log@.service \
            file://thermal-deassert-log@.service \
            file://vr-fault-assert-log@.service \
            file://vr-fault-deassert-log@.service \
            file://vr-fault-event-logger \
            file://smc-assert-log@.service \
            file://smc-deassert-log@.service \
            file://smc-event-logger \
            file://phosphor-multi-gpio-monitor.conf \
            file://power-rail-assert-log@.service \
            file://power-rail-deassert-log@.service \
            file://power-rail-event-logger \
            file://fault-led-assert@.service \
            file://fault-led-deassert@.service \
            file://fault-led \
            file://hotplug-ac-cycle@.service \
            file://hotplug-ac-cycle \
            file://rescan-fru-nic \
            file://rescan-fru-nic-remove@.service \
            file://uart-select-led@.service \
            file://set-uart-select-led \
            file://button-event-logger \
            file://button-event-logger@.service \
            file://drive-fault-led-assert@.service \
            file://drive-fault-led-deassert@.service \
            file://drive-fault-led \
            file://hsc-fault-assert-log@.service \
            file://hsc-fault-deassert-log@.service \
            file://hsc-fault-logger \
            "

RDEPENDS:${PN}:append = " bash"

FILES:${PN} += "${systemd_system_unitdir}/*"

SYSTEMD_SERVICE:${PN} += " \
    reset_btn@.service \
    multi-gpios-sys-init.service \
    assert-post-end.service \
    deassert-post-end.service \
    assert-power-good-drop.service \
    deassert-power-good-drop.service \
    gpio_bypass@.service \
    thermal-assert-log@.service \
    thermal-deassert-log@.service \
    vr-fault-assert-log@.service \
    vr-fault-deassert-log@.service \
    smc-assert-log@.service \
    smc-deassert-log@.service \
    power-rail-assert-log@.service \
    power-rail-deassert-log@.service \
    fault-led-assert@.service \
    fault-led-deassert@.service \
    hotplug-ac-cycle@.service \
    rescan-fru-nic-remove@.service \
    uart-select-led@.service \
    button-event-logger@.service \
    drive-fault-led-assert@.service \
    drive-fault-led-deassert@.service \
    hsc-fault-assert-log@.service \
    hsc-fault-deassert-log@.service \
    "

do_install:append() {
    install -d ${D}${datadir}/${BPN}
    install -m 0644 ${UNPACKDIR}/phosphor-multi-gpio-monitor.json \
                    ${D}${datadir}/${BPN}/phosphor-multi-gpio-monitor.json
    install -m 0644 ${UNPACKDIR}/phosphor-multi-gpio-monitor-evt.json \
                    ${D}${datadir}/${BPN}/phosphor-multi-gpio-monitor-evt.json
    install -m 0644 ${UNPACKDIR}/phosphor-multi-gpio-monitor-t22.json \
                    ${D}${datadir}/${BPN}/phosphor-multi-gpio-monitor-t22.json

    install -d ${D}${systemd_system_unitdir}/
    install -m 0644 ${UNPACKDIR}/*.service ${D}${systemd_system_unitdir}/

    install -d ${D}${libexecdir}/${BPN}
    install -m 0755 ${UNPACKDIR}/reset_btn ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/gpio_bypass ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/multi-gpios-sys-init ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/thermal-event-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/vr-fault-event-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/smc-event-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/assert-power-good-drop ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/deassert-power-good-drop ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/power-rail-event-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/fault-led ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/hotplug-ac-cycle ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/rescan-fru-nic ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/set-uart-select-led ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/button-event-logger ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/drive-fault-led ${D}${libexecdir}/${BPN}/
    install -m 0755 ${UNPACKDIR}/hsc-fault-logger ${D}${libexecdir}/${BPN}/

    install -d ${D}${systemd_system_unitdir}/phosphor-multi-gpio-monitor.service.d
    install -m 0644 ${UNPACKDIR}/phosphor-multi-gpio-monitor.conf \
        ${D}${systemd_system_unitdir}/phosphor-multi-gpio-monitor.service.d/phosphor-multi-gpio-monitor.conf
}
