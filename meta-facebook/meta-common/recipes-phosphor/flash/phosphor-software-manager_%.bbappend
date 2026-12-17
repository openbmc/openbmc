FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

PACKAGECONFIG:append = " \
    cpld-software-update \
    eepromdevice-software-update \
    i2cvr-software-update \
    spi-flash-software-update \
    tpm-software-update \
"
