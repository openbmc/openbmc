# SPDX-FileCopyrightText: Huawei Inc.
#
# SPDX-License-Identifier: Apache-2.0
SUMMARY = "OpenThread Daemon is an OpenThread POSIX build mode that runs OpenThread as a service."
SECTION = "net"
LICENSE = "Apache-2.0 AND BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=543b6fe90ec5901a683320a36390c65f \
                    file://third_party/mbedtls/repo/LICENSE;md5=379d5819937a6c2f1ef1630d341e026d \
                    "
DEPENDS = "readline"
SRC_URI = "git://github.com/openthread/openthread.git;protocol=https;branch=main;tag=v${PV};name=openthread \
           git://github.com/Mbed-TLS/mbedtls.git;protocol=https;branch=mbedtls-3.6;name=mbedtls;destsuffix=${BB_GIT_DEFAULT_DESTSUFFIX}/third_party/mbedtls/repo \
           git://github.com/Mbed-TLS/mbedtls-framework.git;protocol=https;branch=main;name=mbedtlsfw;destsuffix=${BB_GIT_DEFAULT_DESTSUFFIX}/third_party/mbedtls/repo/framework \
           file://0001-posix-backtrace-Reference-sCrashCallback-on-non-gli.patch \
           "

# Submodules (recursively) listed in .gitmodules, at the revisions v${PV} pins
SRCREV_openthread = "bc967cb5ef3f9a5cc880d2327b1c7a222768bb99"
# v3.6.8
SRCREV_mbedtls = "82e69999f91126589a28b70dd75b69fbcabe2711"
SRCREV_mbedtlsfw = "ced31491c5ec907a6be533512f19dc1779230ac1"
SRCREV_FORMAT = "openthread"

UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>\d+(\.\d+)+)$"

inherit cmake

EXTRA_OECMAKE = "-DOT_DAEMON=ON \
                 -DOT_SPINEL_RESET_CONNECTION=ON \
                 -DOT_THREAD_VERSION=1.2 \
                 -DOT_COVERAGE=OFF \
                 -DOT_PLATFORM=posix \
                 -DCMAKE_BUILD_TYPE=Release \
                 "

EXTRA_OECMAKE:append:libc-musl = " -DOT_TARGET_OPENWRT=ON"

CXXFLAGS += "-DOPENTHREAD_CONFIG_LOG_PREPEND_UPTIME=0"
