SUMMARY = "Linux Firmware Loader Daemon"
DESCRIPTION = "The Linux Firmware Loader Daemon monitors the kernel for \
firmware requests and uploads the firmware blobs it has via the sysfs \
interface."
HOMEPAGE = "https://github.com/teg/firmwared"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE-APACHE;md5=7b486c2338d225a1405d979ed2c15ce8 \
                    file://COPYING;md5=daa868b8e1ae17d03228a1145b4060da"

SRC_URI = "git://github.com/teg/firmwared.git;branch=master;protocol=https \
           file://firmwared.service"

PV = "0+git"
SRCREV = "9ce5eaa216ad1fe9fab3af7c3b51fd48f4e33c6b"

# Upstream repo does not tag
UPSTREAM_CHECK_COMMITS = True


DEPENDS = "glib-2.0 systemd"

inherit pkgconfig autotools systemd features_check

REQUIRED_DISTRO_FEATURES = "systemd"

SYSTEMD_SERVICE:${PN} = "firmwared.service"

do_configure:prepend() {
    ${S}/autogen.sh
}

do_install:append() {
    install -d ${D}${systemd_system_unitdir}
    install -m 0644 ${UNPACKDIR}/firmwared.service ${D}${systemd_system_unitdir}
    sed -i -e 's,@BINDIR@,${bindir},g' ${D}${systemd_system_unitdir}/firmwared.service
}
