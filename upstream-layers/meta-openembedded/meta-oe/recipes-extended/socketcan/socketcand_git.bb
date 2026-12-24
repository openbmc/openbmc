SUMMARY = "Socketcand, socketcan over tcp/ip"
LICENSE = "BSD-3-Clause OR GPL-2.0-only"
LIC_FILES_CHKSUM = " \
    file://LICENSES/BSD-3-Clause;md5=4c00cf8b0a04a9441d8fa24850231d00 \
    file://LICENSES/GPL-2.0-only.txt;md5=f9d20a453221a1b7e32ae84694da2c37 \
"

SRC_URI = "git://github.com/linux-can/socketcand;branch=master;protocol=https"
SRCREV = "343fad6ff62fb3dd1275c4e33a08dc382c987020"
UPSTREAM_CHECK_COMMITS = True

inherit meson pkgconfig

PACKAGECONFIG ?= "libconfig libsocketcan"
PACKAGECONFIG[libconfig] = "-Dlibconfig=true,-Dlibconfig=false,libconfig"
PACKAGECONFIG[libsocketcan] = "-Dlibsocketcan=true,-Dlibsocketcan=false,libsocketcan"
