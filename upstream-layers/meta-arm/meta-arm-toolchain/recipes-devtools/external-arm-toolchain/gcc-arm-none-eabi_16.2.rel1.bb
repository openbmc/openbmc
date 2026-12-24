# Copyright (C) 2019 Garmin Ltd. or its subsidiaries
# Released under the MIT license (see COPYING.MIT for the terms)

require arm-binary-toolchain.inc

COMPATIBLE_HOST = "(x86_64|aarch64).*-linux"

SUMMARY = "Arm GNU Toolchain - AArch32 bare-metal target (arm-none-eabi)"
LICENSE = "GPL-3.0-only AND GPL-3.0-or-later WITH GCC-exception-3.1"

LIC_FILES_CHKSUM:aarch64 = "file://share/doc/gcc/Copying.html;md5=4b36e0ae92653ffd33da6d4b8ccb5233"
LIC_FILES_CHKSUM:x86-64 = "file://share/doc/gcc/Copying.html;md5=4b36e0ae92653ffd33da6d4b8ccb5233"

SRC_URI = "https://gitlab.arm.com/api/v4/projects/tooling%2Fgnu-toolchains-for-arm/packages/generic/gnu-toolchain/${PV}/arm-gnu-toolchain-${PV}-${HOST_ARCH}-${BINNAME}.tar.xz;name=gcc-${HOST_ARCH}"
SRC_URI[gcc-aarch64.sha256sum] = "c31a799867bd47b532e24d3d330ca12f61799343e1140a0ab522f03847cc30e2"
SRC_URI[gcc-x86_64.sha256sum] = "1d5335acd8f4174f7bade99840a136b6996e5c6156147d41356939dc4d13c2d2"

S = "${UNPACKDIR}/arm-gnu-toolchain-${PV}-${HOST_ARCH}-${BINNAME}"

UPSTREAM_CHECK_URI = "https://gitlab.arm.com/tooling/gnu-toolchains-for-arm/-/branches"
UPSTREAM_CHECK_REGEX = "releases/(?P<pver>.+)\?"
