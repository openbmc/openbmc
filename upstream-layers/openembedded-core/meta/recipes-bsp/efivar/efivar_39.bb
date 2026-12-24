SUMMARY = "Tools to manipulate UEFI variables"
DESCRIPTION = "efivar provides a simple command line interface to the UEFI variable facility"
HOMEPAGE = "https://github.com/rhboot/efivar"

LICENSE = "LGPL-2.1-or-later"
LIC_FILES_CHKSUM = "file://COPYING;md5=6626bb1e20189cfa95f2c508ba286393"

COMPATIBLE_HOST = "(i.86|x86_64|arm|aarch64|riscv64).*-linux"

SRC_URI = "git://github.com/rhinstaller/efivar.git;branch=main;protocol=https;tag=${PV} \
           file://0002-efivarfs-backport-patch-to-update-file-variable-store-on-SetVariableRT.patch \
           file://0003-fix-march-issue-for-ppc64le.patch \
           "
SRCREV = "c47820c37ac26286559ec004de07d48d05f3308c"

inherit pkgconfig

export CCLD_FOR_BUILD = "${BUILD_CCLD}"

# efisecdb.1 needs mandoc, which oe-core does not have
EXTRA_OEMAKE += "MAN1TARGETS=efivar.1"

do_compile() {
    oe_runmake ERRORS= HOST_CFLAGS="${BUILD_CFLAGS}" HOST_LDFLAGS="${BUILD_LDFLAGS}"
}

do_install() {
    oe_runmake install DESTDIR=${D}
}

BBCLASSEXTEND = "native"

RRECOMMENDS:${PN}:class-target = "kernel-module-efivarfs"

CLEANBROKEN = True
