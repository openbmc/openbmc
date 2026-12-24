SUMMARY = "Standalone Devicetrees for OE selftest"
DESCRIPTION = "Standalone DTB and DTBO files used for external DTB FIT image testing. \
Intentionally self-contained with no kernel source dependencies so any OE-core \
build can run the FIT image selftests without a BSP layer."
SECTION = "kernel"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

inherit devicetree

COMPATIBLE_MACHINE = ".*"

SRC_URI = "\
    file://test-ext.dts \
    file://test-overlay.dts \
"

# The DTBs and DTB symlinks (<symlink>:<target>) provided by this recipe.
# The fitimage oe-selftests expect them in the FIT image.
DT_FILES = "test-ext.dtb test-overlay.dtbo"
TEST_DTB_SYMLINKS = "test-ext-alias.dtb:test-ext.dtb"
# Additional copy of test-ext.dtb, e.g. to override a kernel DTB with the same name
TEST_EXTRA_DTB ?= ""

test_dtbs_add_extra() {
    for symlink in ${TEST_DTB_SYMLINKS}; do
        ln -sf "${symlink#*:}" "$1/${symlink%%:*}"
    done
    if [ -n "${TEST_EXTRA_DTB}" ]; then
        cp "$1/test-ext.dtb" "$1/${TEST_EXTRA_DTB}"
    fi
}

do_install:append() {
    test_dtbs_add_extra "${D}/boot/devicetree"
}

do_deploy:append() {
    test_dtbs_add_extra "${DEPLOYDIR}/devicetree"
}
