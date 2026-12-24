SUMMARY = "A minimalist command line interface to the Music Player Daemon"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=751419260aa954499f7abaabaa882bbe"
HOMEPAGE = "https://www.musicpd.org/clients/mpc/"

inherit meson pkgconfig

DEPENDS += "libmpdclient"

SRC_URI = "git://github.com/MusicPlayerDaemon/mpc;branch=master;protocol=https;tag=v${PV}"
SRCREV = "dfe8a40095e576eae6bfc2bc81d4680ffb88fc6a"
UPSTREAM_CHECK_GITTAGREGEX = "v(?P<pver>\d+(\.\d+)+)"

