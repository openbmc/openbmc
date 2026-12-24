# Copyright (C) 2020 Texas Instruments Inc.
# Released under the MIT license (see COPYING.MIT for the terms)

require arm-binary-toolchain.inc

COMPATIBLE_HOST = "(x86_64|aarch64).*-linux"

SUMMARY = "Arm GNU Toolchain - AArch64 bare-metal target (aarch64-none-elf)"
LICENSE = "GPL-3.0-only AND GPL-3.0-or-later WITH GCC-exception-3.1"

LIC_FILES_CHKSUM:aarch64 = "file://share/doc/gcc/Copying.html;md5=4b36e0ae92653ffd33da6d4b8ccb5233"
LIC_FILES_CHKSUM:x86-64 = "file://share/doc/gcc/Copying.html;md5=4b36e0ae92653ffd33da6d4b8ccb5233"

SRC_URI = "https://gitlab.arm.com/api/v4/projects/tooling%2Fgnu-toolchains-for-arm/packages/generic/gnu-toolchain/${PV}/arm-gnu-toolchain-${PV}-${HOST_ARCH}-${BINNAME}.tar.xz;name=gcc-${HOST_ARCH}"
SRC_URI[gcc-x86_64.sha256sum] = "991ed181f91dd36cdb2eb0b800f5ae7cbfd6f350c47b8e2fcc137f14cdb85bbc"
SRC_URI[gcc-aarch64.sha256sum] = "71ae9ed16df5fc7a22667060ab8444e1a115be817dd2021909fa4141d5b727e4"

S = "${UNPACKDIR}/arm-gnu-toolchain-${PV}-${HOST_ARCH}-${BINNAME}"

UPSTREAM_CHECK_URI = "https://gitlab.arm.com/tooling/gnu-toolchains-for-arm/-/branches"
UPSTREAM_CHECK_REGEX = "releases/(?P<pver>.+)\?"
