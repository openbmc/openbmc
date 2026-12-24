SUMMARY = "OpenSource WebSocket Toolkit"
DESCRIPTION = "noPoll is a OpenSource WebSocket implementation (RFC 6455), \
written in ansi C, that allows building pure WebSocket solutions or to \
provide WebSocket support to existing TCP oriented applications.\
\
noPoll provides support for WebSocket (ws://) and TLS (secure) WebSocket (wss://),\
allowing message based (handler notified) programming or stream oriented access."

HOMEPAGE = "http://www.aspl.es/nopoll/"
LICENSE = "LGPL-2.1-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=f0504124678c1b3158146e0630229298 \
                   "
DEPENDS = "openssl"
SRC_URI = "https://www.aspl.es/nopoll/downloads/nopoll-${PV}.tar.gz \
          "
SRC_URI[sha256sum] = "80bfa3e0228e88e290dd23eb94d9bb1f4d726fb117c11cfb048cbdd1d71d379a"

UPSTREAM_CHECK_REGEX = "nopoll-(?P<pver>\d+(\.\d+)+\.b\d+)\.tar\.gz"

inherit autotools pkgconfig

EXTRA_OECONF += "--disable-nopoll-doc"

LDFLAGS += "-lpthread"
