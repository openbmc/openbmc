require u-boot-common-aspeed-sdk_${PV}.inc

UBOOT_MAKE_TARGET ?= "DEVICE_TREE=${UBOOT_DEVICETREE}"

require recipes-bsp/u-boot/u-boot.inc

PROVIDES += "u-boot"
DEPENDS += "bc-native dtc-native"

SRC_URI:append:df-phosphor-mmc = " file://u-boot-env-ast2600.txt"
FILESEXTRAPATHS:prepend := "${THISDIR}/../../recipes-kernel/linux/linux-aspeed:"
SRC_URI += " \
            file://rsa_oem_dss_key.pem;sha256sum=d47eb0d0ca55888c9c34174c99249486c649847bd228cbc9ede3be1a9c37e89f \
            file://rsa_pub_oem_dss_key.pem;sha256sum=a4b0cb972731a00bed39112bff32abb76638e314a8fd9091cbba90f5f78010a4 \
            file://rsa_oem_fitimage_key.key;sha256sum=25d7b16c4d7c4999e592d7e45db1563e439c3b9672b189ddae86d624936a688c \
            file://rsa_oem_fitimage_key.crt;sha256sum=83bbaab39dfb4e2badb2a40c6796975cb796d937ed44eecfb4d3107166a33abc \
            file://user/ \
           "

SOCSEC_SIGN_KEY ?= "${UNPACKDIR}/rsa_oem_dss_key.pem"
SOCSEC_SIGN_ALGO ?= "RSA4096_SHA512"
SOCSEC_SIGN_EXTRA_OPTS ?= "--stack_intersects_verification_region=false --rsa_key_order=big"

OTPTOOL_USER_DIR ?= "${UNPACKDIR}/user"

inherit socsec-sign
inherit otptool

UBOOT_ENV_SIZE:df-phosphor-mmc = "0x10000"
UBOOT_ENV:df-phosphor-mmc = "u-boot-env"
UBOOT_ENV_SUFFIX:df-phosphor-mmc = "bin"
UBOOT_ENV_SRC:df-phosphor-mmc = "u-boot-env-ast2600.txt"

do_compile:append() {
    if [ -n "${UBOOT_ENV}" ]
    then
        # Generate redundant environment image
        ${B}/tools/mkenvimage -r -s ${UBOOT_ENV_SIZE} -o ${B}/${UBOOT_ENV_BINARY} ${UNPACKDIR}/${UBOOT_ENV_SRC}
    fi
}
