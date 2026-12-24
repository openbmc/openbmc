SUMMARY = "cargo applet to build and install C-ABI compatible dynamic and static libraries."
HOMEPAGE = "https://crates.io/crates/cargo-c"
LICENSE = "MIT"
LIC_FILES_CHKSUM = " \
    file://LICENSE;md5=384ed0e2e0b2dac094e51fbf93fdcbe0 \
"

SRC_URI = "crate://crates.io/cargo-c/${PV};name=cargo-c \
           file://0001-parking-lot-Use-libc-SYS_futex_time64-on-riscv32.patch;patchdir=../parking_lot_core-0.9.12/ \
           file://0002-cargo-omit-host-triple-from-unit-metadata-hash.patch;patchdir=../cargo-0.101.0/ \
           file://0003-cargo-keep-host-deps-out-of-the-target-C-metadata-hash.patch;patchdir=../cargo-0.101.0/ \
"
SRC_URI[cargo-c.sha256sum] = "489d4becd9fa75bf5b50af47267c88d2dcc6206a2850dc1f4f59d5e37d11e9c1"
S = "${CARGO_VENDORING_DIRECTORY}/cargo-c-${PV}"

DEBUG_PREFIX_MAP += "-ffile-prefix-map=${CARGO_HOME}=${TARGET_DBGSRC_DIR}"

inherit cargo cargo-update-recipe-crates pkgconfig

DEPENDS = "openssl curl sqlite3 libgit2"

require ${BPN}-crates.inc

BBCLASSEXTEND = "native"
