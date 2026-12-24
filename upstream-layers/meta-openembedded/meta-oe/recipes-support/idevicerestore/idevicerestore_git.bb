SUMMARY = "A command-line application to restore firmware files to iOS devices"
LICENSE = "LGPL-3.0-or-later"
LIC_FILES_CHKSUM = "\
    file://COPYING;md5=e6a600fd5e1d9cbde2d983680233ad02 \
"

HOMEPAGE = "http://www.libimobiledevice.org/"

DEPENDS = "libirecovery libimobiledevice libzip curl libimobiledevice-glue openssl libtatsu"

PV = "1.0.1+git"

SRCREV = "ed14f0693d80947f539c2a7597999fb90ee1dcf9"
SRC_URI = "git://github.com/libimobiledevice/idevicerestore;protocol=https;branch=master"

# PV tracks master, which is ahead of the only release tag (1.0.0), so a
# tag-based check can never resolve >= PV.
UPSTREAM_CHECK_COMMITS = True

inherit autotools pkgconfig
