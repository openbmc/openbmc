SUMMARY = "Receive a forwarded serial from serial-forward and provide a PTY"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=ebb5c50ab7cab4baeffba14977030c07"
SECTION = "console/network"
SRCREV = "07c6fdede0870edc37a8d51d033b6e7e29aa7c91"
PV = "1.1+git"

FILESEXTRAPATHS:prepend := "${THISDIR}/serial-forward:"
SRC_URI = "git://github.com/freesmartphone/cornucopia.git;protocol=https;branch=master \
           file://0001-correct-the-typo-in-include-file-name-string.h.patch;striplevel=3 \
          "
UPSTREAM_CHECK_COMMITS = True
S = "${UNPACKDIR}/${BP}/tools/serial_forward"

inherit autotools native

do_deploy[sstate-outputdirs] = "${DEPLOY_DIR_IMAGE}"
do_deploy() {
    install -d ${DEPLOY_DIR_IMAGE}
    install -m 0755 ${B}/src/pty_forward ${DEPLOY_DIR_IMAGE}/pty-forward
}

addtask deploy before do_package after do_install
