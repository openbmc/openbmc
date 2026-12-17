FILESEXTRAPATHS:prepend := "${THISDIR}/u-boot-nuvoton:${THISDIR}/../../../meta-yosemite4/recipes-bsp/u-boot/u-boot-aspeed-sdk:"

SRC_URI += " \
    file://yosemite4-common.cfg \
    file://yosemite4.cfg \
"
