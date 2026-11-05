FILESEXTRAPATHS:prepend := "${THISDIR}/${PN}:"

# We need the anacapa override here because there is already a machine-type
# override.  If we don't set the override then the machine-type one takes
# precedent.
OBMC_CONSOLE_HOST_TTY:anacapa = "ttyS0"

# Install udev rules for NIC USB-ACM console auto-start. The matching
# per-NIC server configs are installed by the shared fb obmc-console bbappend
# via OBMC_CONSOLE_TTYS_NIC (see conf/recipes/fb-consoles.inc).
SRC_URI:append = " file://99-anacapa-usb-acm.rules"

do_install:append() {
    install -d ${D}${sysconfdir}/udev/rules.d
    install -m 0644 ${UNPACKDIR}/99-anacapa-usb-acm.rules \
        ${D}${sysconfdir}/udev/rules.d/99-anacapa-usb-acm.rules
}
