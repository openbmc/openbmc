# Copyright (c) 2022, Snap Inc.
# Released under the MIT license (see COPYING.MIT for the terms)
SUMMARY = "Cross-platform Rust reimplementation of the GNU coreutils"
HOMEPAGE = "https://github.com/uutils/coreutils"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=e74349878141b240070458d414ab3b64"

inherit ptest-cargo cargo-update-recipe-crates

SRC_URI = " \
    git://github.com/uutils/coreutils.git;protocol=https;branch=main;tag=${PV} \
    file://0001-tests-don-t-embed-CARGO_TARGET_TMPDIR-at-compile-time.patch \
    file://0002-tests-skip-locale-dependent-tests-when-the-locale-is.patch \
    file://run-ptest \
"

SRCREV = "07b76df463390fd56856725201ae52df5df0a063"

require ${BPN}-crates.inc

# Only claim coreutils when selected, separately for each of the target, native
# and nativesdk variants. Unlike world, universe builds every recipe, so an
# unconditional PROVIDES makes both recipes provide coreutils in the same build.
PROVIDES = "${@'coreutils' if d.getVar('PREFERRED_PROVIDER_' + d.getVar('PN').replace('uutils-', '')) == d.getVar('PN') else ''}"
RPROVIDES:${PN} = "coreutils"

# This recipe is a drop-in replacement for coreutils and cannot coexist with it,
# so only build it in world/universe when it is the selected provider. Otherwise
# both recipes end up in the same task graph as explicit targets (PREFERRED_PROVIDER
# only disambiguates dependencies, not targets) and bitbake warns that multiple
# .bb files provide coreutils.
EXCLUDE_FROM_WORLD = "${@'False' if d.getVar('PREFERRED_PROVIDER_coreutils') == 'uutils-coreutils' else 'True'}"

PACKAGECONFIG ?= "${@bb.utils.filter('DISTRO_FEATURES', 'selinux systemd', d)}"
PACKAGECONFIG[selinux] = "--features feat_selinux,,clang-native libselinux-native libselinux"
PACKAGECONFIG[systemd] = "--features feat_systemd_logind,,systemd"

CARGO_BUILD_FLAGS += "--features unix --features feat_external_libstdbuf"

# The code which follows is strongly inspired from the GNU coreutils bitbake recipe:

# df mktemp nice printenv base32 base64 are not included in this, see base_bindir_progs_extra
bindir_progs = "[ arch basename cksum comm csplit cut dir dircolors dirname du \
                env expand expr factor fmt fold groups head hostid id install \
                join link logname md5sum mkfifo nl nohup nproc od paste pathchk \
                pinky pr printf ptx readlink realpath seq sha1sum sha224sum sha256sum \
                sha384sum sha512sum shred shuf sort split stdbuf sum tac tail tee test timeout \
                tr truncate tsort tty unexpand uniq unlink uptime users vdir wc who whoami yes"

bindir_progs += "${@bb.utils.contains('PACKAGECONFIG', 'selinux', 'chcon runcon', '', d)}"

base_bindir_progs = "cat chgrp chmod chown cp date dd echo false hostname kill ln ls mkdir \
                     mknod mv pwd rm rmdir sleep stty sync touch true uname stat"

sbindir_progs = "chroot"

FILES:${PN}:append = " ${libdir}/coreutils/libstdbuf.so"
inherit update-alternatives

# Higher than busybox (which uses 50)
ALTERNATIVE_PRIORITY = "100"

# Higher than net-tools (which uses 100)
ALTERNATIVE_PRIORITY[hostname] = "110"

# Like GNU coreutils, these are linked in ${base_bindir} rather than ${bindir}.
base_bindir_progs_extra = "base32 base64 df mktemp nice printenv"

ALTERNATIVE:${PN} = "${bindir_progs} ${base_bindir_progs} ${sbindir_progs} ${base_bindir_progs_extra}"

# Use the multicall binary named "coreutils" for symlinks
ALTERNATIVE_TARGET = "${bindir}/coreutils"

python __anonymous() {
    for prog in (d.getVar('base_bindir_progs') + ' ' + d.getVar('base_bindir_progs_extra')).split():
        d.setVarFlag('ALTERNATIVE_LINK_NAME', prog, '%s/%s' % (d.getVar('base_bindir'), prog))

    for prog in d.getVar('sbindir_progs').split():
        d.setVarFlag('ALTERNATIVE_LINK_NAME', prog, '%s/%s' % (d.getVar('sbindir'), prog))
}

BBCLASSEXTEND = "native nativesdk"

do_configure:prepend() {
    rm -f ${S}/.cargo/config.toml
}

export LIBSTDBUF_DIR = "${libdir}/coreutils"

do_install:append() {
    mkdir -p ${D}${libdir}/coreutils
    install -m 0755 ${B}/target/${CARGO_TARGET_SUBDIR}/libstdbuf.so ${D}${libdir}/coreutils/libstdbuf.so
}

# ptest-runner provides the ptest user that run-ptest switches to; util-linux
# provides setpriv
RDEPENDS:${PN}-ptest += "e2fsprogs gzip tzdata ptest-runner util-linux"
RDEPENDS:${PN}-ptest:append:libc-musl = " binutils"

# Tests that cannot pass in the ptest environment. Note that the test
# harness skips by substring, so a skip also covers longer names starting
# with it. Review this list on every upgrade:
# - the test_env tests exec "sh" with a custom argv[0] via --argv0, but
#   busybox (the sh of the ptest image) dispatches applets by argv[0] and
#   rejects names that do not match an applet
# - test_logname expects a utmp entry, which the ptest user does not have
#   under ptest-runner
# - test_dd::test_large_bs_does_not_fault_in_copy_buffer allocates a
#   4 GiB copy buffer without touching its pages, which the kernel's
#   overcommit heuristic refuses with only 1 GB of guest RAM
# - test_tail::test_pid_controls_nonblocking_mode observes O_NONBLOCK via
#   /proc and never sees the input opened under qemu (passes natively)
RUST_TEST_ARGS = " \
    --skip test_env::test_debug_always_quotes_executed_command \
    --skip test_env::test_env_overwrite_arg0 \
    --skip test_env::test_env_arg_argv0_overwrite \
    --skip test_env::test_option_value_starting_with_split_string_is_not_split \
    --skip test_env::test_short_option_attached_value_keeps_leading_equals \
    --skip test_logname::test_normal \
    --skip test_logname::test_output_format \
    --skip test_dd::test_large_bs_does_not_fault_in_copy_buffer \
    --skip test_tail::test_pid_controls_nonblocking_mode \
"

do_install_ptest() {
    install -d ${D}${PTEST_PATH}/tests
    cp -R --no-preserve=ownership ${S}/tests/fixtures ${D}${PTEST_PATH}/tests/

    # uutests looks beside the test executable for coreutils, and the stdbuf
    # search-order test looks in its deps subdirectory for libstdbuf.so.
    ln -s ${bindir}/coreutils ${D}${PTEST_PATH}/coreutils
    ln -s ${libdir}/coreutils ${D}${PTEST_PATH}/deps
}
