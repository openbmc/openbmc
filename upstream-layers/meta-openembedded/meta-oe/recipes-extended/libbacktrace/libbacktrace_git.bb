# Copyright (C) 2021 Khem Raj <raj.khem@gmail.com>
# Released under the MIT license (see COPYING.MIT for the terms)

SUMMARY = "A C library that may be linked into a C/C++ program to produce symbolic backtraces"
HOMEPAGE = "https://github.com/ianlancetaylor/libbacktrace"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=24b5b3feec63c4be0975e1fea5100440"

DEPENDS += "libunwind"

SRC_URI = "git://github.com/ianlancetaylor/libbacktrace;protocol=https;branch=master"

PV = "1.0+git"
SRCREV = "0b9b49cf4a2c9229fc052d6716e1528b2f23e91a"

# The current PV is not a git tag but a README content
UPSTREAM_CHECK_COMMITS = True


inherit autotools

EXTRA_OECONF += "--with-system-libunwind --enable-shared --disable-static"

do_configure() {
    oe_runconf
}

RDEPENDS:${PN}-dev = ""

# libunwind does not support RISCV32 yet
COMPATIBLE_HOST:riscv32 = "null"
