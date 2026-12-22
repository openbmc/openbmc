FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

# Co-install cpu-boot-done and its assert/deassert oneshot units with
# phosphor-multi-gpio-monitor.json because the JSON directly references
# these unit names as GPIO event targets.
SRC_URI:append = " \
    file://cpu-boot-done \
    file://cpu-boot-done-assert.service \
    file://cpu-boot-done-deassert.service \
    file://phosphor-multi-gpio-monitor.conf \
    file://phosphor-multi-gpio-monitor.json \
"

FILES:${PN}-monitor += " \
    ${libexecdir}/${BPN}/cpu-boot-done \
    ${systemd_system_unitdir}/cpu-boot-done-assert.service \
    ${systemd_system_unitdir}/cpu-boot-done-deassert.service \
    ${systemd_system_unitdir}/phosphor-multi-gpio-monitor.service.d/ \
"

SYSTEMD_SERVICE:${PN}-monitor += " \
    cpu-boot-done-assert.service \
    cpu-boot-done-deassert.service \
"

do_install:append() {
    install -d "${D}${datadir}/${BPN}"
    install -m 0644 "${UNPACKDIR}/phosphor-multi-gpio-monitor.json" \
        "${D}${datadir}/${BPN}/phosphor-multi-gpio-monitor.json"

    unitdir="${D}${systemd_system_unitdir}"
    dropin="${unitdir}/phosphor-multi-gpio-monitor.service.d"
    install -d "${dropin}"
    install -m 0644 "${UNPACKDIR}/phosphor-multi-gpio-monitor.conf" \
        "${dropin}/phosphor-multi-gpio-monitor.conf"

    install -d "${D}${libexecdir}/${BPN}"
    install -m 0755 "${UNPACKDIR}/cpu-boot-done" \
        "${D}${libexecdir}/${BPN}/cpu-boot-done"

    install -d "${unitdir}"
    install -m 0644 "${UNPACKDIR}/cpu-boot-done-assert.service" \
        "${unitdir}/"
    install -m 0644 "${UNPACKDIR}/cpu-boot-done-deassert.service" \
        "${unitdir}/"
}
