FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

# Keep the :baliisland override because fb-consoles.inc sets
# OBMC_CONSOLE_HOST_TTY:fb-compute = "ttyS2", which takes precedence
# over an un-overridden assignment.
OBMC_CONSOLE_HOST_TTY:baliisland = "VSER14"

OBMC_CONSOLE_TTYS = " \
    ttyUSB1 ttyUSB3 \
    VSER0 VSER1 VSER2 VSER3 VSER4 VSER5 VSER6 VSER7 \
    VSER8 VSER9 VSER10 VSER11 VSER12 VSER13 VSER14 VSER15 \
    VSER16 VSER17 VSER18 VSER19 VSER20 VSER21 VSER22 VSER23 \
    VSER24 VSER25 VSER26 VSER27 VSER28 VSER29 VSER30 VSER31 \
"

SRC_URI:append = " \
    file://81-obmc-console-usb.rules \
    file://use-service-VSER.conf \
"

FILES:${PN} += " \
    ${nonarch_base_libdir}/udev/rules.d/81-obmc-console-usb.rules \
    ${systemd_system_unitdir}/obmc-console@*.service.d/use-service-VSER.conf \
"

do_install:append() {
    install -d ${D}${nonarch_base_libdir}/udev/rules.d
    install -m 0644 ${UNPACKDIR}/81-obmc-console-usb.rules \
        ${D}${nonarch_base_libdir}/udev/rules.d/

    unitdir="${D}${systemd_system_unitdir}"
    for i in $(seq 0 31); do
        install -d "${unitdir}/obmc-console@VSER${i}.service.d"
        install -m 0644 ${UNPACKDIR}/use-service-VSER.conf \
            "${unitdir}/obmc-console@VSER${i}.service.d/use-service-VSER.conf"
    done
}
