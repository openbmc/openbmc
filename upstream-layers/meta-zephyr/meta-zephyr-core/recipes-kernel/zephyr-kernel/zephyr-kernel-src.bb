include zephyr-kernel-src.inc

ZEPHYR_TEST_SRCDIR = "tests/legacy/kernel/"

INHIBIT_DEFAULT_DEPS = True

do_configure[noexec] = True
do_compile[noexec] = True
do_install () {
    kerneldir=${D}/usr/src/zephyr
    install -d $kerneldir
    cp -r ${S}/* $kerneldir
}

PACKAGES = "${PN}"
FILES:${PN} = "/usr/src/zephyr"

SYSROOT_DIRS += "/usr/src/zephyr"
