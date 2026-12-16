FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

inherit obmc-phosphor-systemd

PACKAGECONFIG:append = " \
    nvmesensor \
"

SRC_URI:append = " \
    file://after-host0-state.conf \
"

SYSTEMD_OVERRIDE:${PN}:append = " \
    after-host0-state.conf:xyz.openbmc_project.hwmontempsensor.service.d/after-host0-state.conf \
    after-host0-state.conf:xyz.openbmc_project.psusensor.service.d/after-host0-state.conf \
"
