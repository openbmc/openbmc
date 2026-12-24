# SPDX-FileCopyrightText: Huawei Inc.
#
# SPDX-License-Identifier: Apache-2.0
SUMMARY = "OpenThread Border Router"
SECTION = "net"
LICENSE = "BSD-3-Clause AND MIT AND Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=87109e44b2fda96a8991f27684a7349c \
                    file://third_party/cJSON/repo/LICENSE;md5=218947f77e8cb8e2fa02918dc41c50d0 \
                    file://third_party/cpp-httplib/repo/LICENSE;md5=1321bdf796c67e3a8ab8e352dd81474b \
                    file://third_party/openthread/repo/LICENSE;md5=543b6fe90ec5901a683320a36390c65f \
                    file://third_party/openthread/repo/third_party/mbedtls/repo/LICENSE;md5=379d5819937a6c2f1ef1630d341e026d \
                    "
DEPENDS = "autoconf-archive dbus readline jsoncpp boost libnetfilter-queue protobuf protobuf-native"
OT_DIR = "${BB_GIT_DEFAULT_DESTSUFFIX}/third_party/openthread/repo"
SRC_URI = "git://github.com/openthread/ot-br-posix.git;protocol=https;branch=main;tag=v${PV};name=otbr \
           git://github.com/openthread/openthread.git;protocol=https;branch=main;name=openthread;destsuffix=${OT_DIR} \
           git://github.com/Mbed-TLS/mbedtls.git;protocol=https;branch=mbedtls-3.6;name=mbedtls;destsuffix=${OT_DIR}/third_party/mbedtls/repo \
           git://github.com/Mbed-TLS/mbedtls-framework.git;protocol=https;branch=main;name=mbedtlsfw;destsuffix=${OT_DIR}/third_party/mbedtls/repo/framework \
           git://github.com/DaveGamble/cJSON.git;protocol=https;branch=master;name=cjson;destsuffix=${BB_GIT_DEFAULT_DESTSUFFIX}/third_party/cJSON/repo \
           git://github.com/yhirose/cpp-httplib.git;protocol=https;branch=master;name=httplib;destsuffix=${BB_GIT_DEFAULT_DESTSUFFIX}/third_party/cpp-httplib/repo \
           file://0001-cmake-Disable-nonnull-compare-warning-on-gcc.patch \
           file://default-cxx-std.patch \
           file://0001-x509_crt-Zero-initialize-mbedtls_x509_time-at-declar.patch;patchdir=third_party/openthread/repo \
           file://0001-posix-backtrace-Reference-sCrashCallback-on-non-gli.patch;patchdir=third_party/openthread/repo \
           "

# Submodules (recursively) listed in .gitmodules, at the revisions v${PV} pins
SRCREV_otbr = "5b0d73192274a325a311e2569c5324d244beabaf"
SRCREV_openthread = "d1f8c0a6badbfbd3ed60b5ed62e82826c6ba1a84"
# v3.6.8
SRCREV_mbedtls = "82e69999f91126589a28b70dd75b69fbcabe2711"
SRCREV_mbedtlsfw = "ced31491c5ec907a6be533512f19dc1779230ac1"
SRCREV_cjson = "cf97c6f066d81fdbba4ef722cfd327bbbba2365c"
# v0.19.0
SRCREV_httplib = "03cf43ebaa55f27a2778bed870ea3549f7e84e2c"
SRCREV_FORMAT = "otbr"

UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>\d+(\.\d+)+)$"

SYSTEMD_SERVICE:${PN} = "otbr-agent.service"

inherit pkgconfig cmake systemd

# Use -std=c++20 for fixing
# recipe-sysroot/usr/include/c++/15.1.0/ciso646:46:4: error: #warning "<ciso646> is deprecated in C++17, use <version> to detect implementation-specific macros" [-Werror=cpp]
CXXFLAGS += "-std=c++20 -Wno-error=attributes"
# musl CMSG_NXTHDR mixes size_t and ptrdiff_t
CXXFLAGS:append:libc-musl:toolchain-clang = " -Wno-error=sign-compare"
LDFLAGS:append:riscv32 = " -latomic"

EXTRA_OECMAKE = "-DBUILD_TESTING=OFF \
                 -DOTBR_DBUS=ON \
                 -DOTBR_REST=ON \
                 -DOTBR_WEB=OFF \
                 -DCMAKE_LIBRARY_PATH=${libdir} \
                 -DOT_POSIX_PRODUCT_CONFIG=${sysconfdir}/openthread.conf.example \
                 -DOT_POSIX_FACTORY_CONFIG=${sysconfdir}/openthread.conf.example \
                 -DOTBR_MDNS=openthread \
                 -DOTBR_BACKBONE_ROUTER=ON \
                 -DOTBR_BORDER_ROUTING=ON \
                 -DOTBR_BORDER_AGENT=ON \
                 -DOT_SPINEL_RESET_CONNECTION=ON \
                 -DOT_TREL=ON \
                 -DOT_MLR=ON \
                 -DOT_SRP_SERVER=ON \
                 -DOT_ECDSA=ON \
                 -DOT_SERVICE=ON \
                 -DOTBR_DUA_ROUTING=ON \
                 -DOT_DUA=ON \
                 -DOT_BORDER_ROUTING_NAT64=ON \
                 -DOTBR_INFRA_IF_NAME=eth0 \
                 -DOTBR_NO_AUTO_ATTACH=1 \
                 -DOT_REFERENCE_DEVICE=ON \
                 -DOT_DHCP6_CLIENT=ON \
                 -DOT_DHCP6_SERVER=ON \
                 -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
                 -DOTBR_VERSION=${PV} \
                 "

RDEPENDS:${PN} = "iproute2 ipset"

RCONFLICTS:${PN} = "ot-daemon"

FILES:${PN} += "${systemd_unitdir}/*"
FILES:${PN} += "${datadir}/*"
