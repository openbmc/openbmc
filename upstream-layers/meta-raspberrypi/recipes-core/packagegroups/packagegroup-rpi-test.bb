DESCRIPTION = "RaspberryPi Test Packagegroup"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

COMPATIBLE_MACHINE = "^rpi$"

RDEPENDS:${PN} = "\
    bcm2835-tests \
    raspi-gpio \
    rpio \
    rpi-gpio \
    python3-adafruit-circuitpython-register \
    python3-adafruit-platformdetect \
    python3-adafruit-pureio \
    python3-rtimu \
    connman \
    connman-client \
    wireless-regdb-static \
    bluez5 \
"

RDEPENDS:${PN}:append:rpi:armv7a = " pi-blaster"
RDEPENDS:${PN}:append:rpi:armv7ve = " pi-blaster"

RRECOMMENDS:${PN} = "\
    ${@"bigbuckbunny-1080p bigbuckbunny-480p bigbuckbunny-720p" if d.getVar("LAYERDIR_meta-oe-multimedia") else ""} \
    ${MACHINE_EXTRA_RRECOMMENDS} \
"
