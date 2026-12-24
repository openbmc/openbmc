SUMMARY = "Reboot the device to a specific mode."

LICENSE = "GPL-3.0-or-later"
LIC_FILES_CHKSUM = "file://LICENSE;md5=84dcc94da3adb52b53ae4fa38fe49e5d"

SRC_URI = "git://gitlab.com/postmarketOS/reboot-mode.git;protocol=https;branch=master"
SRCREV = "79ee4bec82a910a29967b8608ab6750bcb0736ad"


# Upstream repo has not made releases/tags after 1.0.0
UPSTREAM_CHECK_COMMITS = True

do_compile() {
    ${CC} ${CFLAGS} ${LDFLAGS} ${S}/reboot-mode.c -o ${B}/reboot-mode
}

do_install() {
    install -D -m 0755 ${B}/reboot-mode ${D}${bindir}/reboot-mode
}
