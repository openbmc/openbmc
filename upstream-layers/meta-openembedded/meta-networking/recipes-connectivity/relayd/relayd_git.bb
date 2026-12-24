DESCRIPTION = "Layer 3 relay daemon"
SECTION = "console/network"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://main.c;endline=17;md5=86aad799085683e0a2e1c2684a20bab2"

DEPENDS = "libubox"

SRC_URI = "git://git.openwrt.org/project/relayd.git;protocol=https;branch=master"

SRCREV = "708a76faa7a1f2f62af83303efea0eb760d99c62"
PV = "0.0.1+git"

UPSTREAM_CHECK_COMMITS = True


inherit cmake

EXTRA_OECMAKE += "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"

CFLAGS:append:toolchain-clang = " -Wno-error=gnu-variable-sized-type-not-at-end"
