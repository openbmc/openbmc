SUMMARY = "Kernel selftest for Linux"
DESCRIPTION = "Kernel selftest for Linux"
LICENSE = "GPL-2.0-only"

LIC_FILES_CHKSUM = "file://COPYING;md5=bbea815ee2795b2f4230826c0c6b8814"

DEPENDS = "rsync-native llvm-native libcap"
# net: libbpf (elfutils, zlib), YNL code generation (python3-pyyaml-native,
# python3-jsonschema-native), reuseport_bpf_numa (numactl) and tcp_mmap (openssl)
DEPENDS += "elfutils numactl openssl python3-jsonschema-native python3-pyyaml-native zlib"
# net and net/lib build their BPF objects with clang, whatever the toolchain
DEPENDS += "clang-native"

S = "${UNPACKDIR}"

# for musl libc
SRC_URI:append:libc-musl = "\
                      file://userfaultfd.patch \
                      "

# Fix liburing detection (from Linux v7.0)
MM_PATCH = "file://0001-selftests-mm-pass-down-full-CC-and-CFLAGS-to-check_c.patch"

SRC_URI += "file://run-ptest \
            file://COPYING \
            file://0001-selftests-timers-Fix-clock_adjtime-for-newer-32-bit-.patch \
            file://0001-selftests-filelock-zero-initialize-struct-flock-in-o.patch \
            file://0001-selftests-filelock-fix-the-test-plan-count-in-ofdloc.patch \
            file://0001-selftests-cgroup-memcontrol-keep-anon-page-touches-f.patch \
            file://0001-selftests-filesystems-idmapped_tmpfile-chown-the-lay.patch \
            file://0001-selftests-core-fix-unshare_test-with-large-fs.nr_ope.patch \
            file://0001-selftests-proc-proc-empty-vm-treat-pkey_alloc-ENOSPC.patch \
            file://0001-selftests-proc-read-tolerate-tasks-exiting-during-th.patch \
            file://0001-selftests-sched-install-cs_prctl_test-from-the-outpu.patch \
            file://0001-selftests-sched-skip-cs_prctl_test-when-core-schedul.patch \
            file://0001-selftests-gpio-expect-gpio-mockup-to-reject-an-empty.patch \
            file://0001-selftests-gpio-skip-the-gpio-cdev-uaf-v1-tests-witho.patch \
            file://0001-selftests-splice-skip-the-kernfs-checks-without-test.patch \
            file://0001-selftests-syscall_user_dispatch-build-sud_benchmark-.patch \
            file://0001-selftests-lsm-check-lsm_get_self_attr-errno-before-a.patch \
            file://0001-selftests-lsm-skip-correct_lsm_list_modules-without-.patch \
            file://0001-selftests-cgroup-skip-the-cpu.max-tests-without-CONF.patch \
            file://0001-selftests-filesystems-binderfs-skip-binderfs_stress-.patch \
            file://0001-selftests-kvm-skip-nx_huge_pages_test.sh-without-KVM.patch \
            file://0001-selftests-watchdog-skip-when-there-is-no-watchdog-de.patch \
            file://0001-selftests-net-udpgro_fwd-don-t-hang-when-the-iperf3-.patch \
            file://0001-selftests-net-udpgro_fwd-skip-the-UDP-tunnel-tests-w.patch \
            file://0001-selftests-net-icmp-skip-without-tcpdump.patch \
            file://0001-selftests-cgroup-wait-for-the-frozen-state-in-test_f.patch \
            ${@bb.utils.contains('PACKAGECONFIG', 'mm', '${MM_PATCH}', '', d)} \
            "

# now we just test bpf and mm (formerly known as vm)
# we will append other kernel selftest in the future
# bpf was added in 4.10 with: https://github.com/torvalds/linux/commit/5aa5bd14c5f8660c64ceedf14a549781be47e53d
# if you have older kernel than that you need to remove it from PACKAGECONFIG
PACKAGECONFIG ??= "firmware"
# bpf needs working clang compiler anyway
PACKAGECONFIG:append:toolchain-clang:x86-64 = " bpf"
PACKAGECONFIG:remove:x86 = "bpf"
PACKAGECONFIG:remove:arm = "bpf mm"
# host ptrace.h is used to compile BPF target but mips ptrace.h is needed
# progs/loop1.c:21:9: error: incomplete definition of type 'struct user_pt_regs'
# m = PT_REGS_RC(ctx);
PACKAGECONFIG:remove:qemumips = "bpf"
PACKAGECONFIG:remove:riscv64 = "bpf"
PACKAGECONFIG:remove:riscv32 = "bpf"

PACKAGECONFIG[bpf] = ",,elfutils elfutils-native libcap libcap-ng rsync-native python3-docutils-native,"
PACKAGECONFIG[firmware] = ",,libcap, bash"
PACKAGECONFIG[mm] = ",,libcap liburing numactl, libgcc bash"

do_patch[depends] += "virtual/kernel:do_shared_workdir"
do_compile[depends] += "virtual/kernel:do_install"

inherit module-base kernel-arch ptest python3native siteinfo

DEBUG_PREFIX_MAP:remove = "-fcanon-prefix-map"

TEST_LIST = "\
    ${@bb.utils.filter('PACKAGECONFIG', 'bpf firmware mm', d)} \
    acct \
    breakpoints \
    cachestat \
    cgroup \
    clone3 \
    core \
    coredump \
    cpufreq \
    cpu-hotplug \
    dmabuf-heaps \
    efivarfs \
    filelock \
    filesystems \
    filesystems/binderfs \
    filesystems/epoll \
    fpu \
    ftrace \
    futex \
    gpio \
    ipc \
    kcmp \
    kvm \
    landlock \
    locking \
    lsm \
    membarrier \
    mincore \
    mount \
    mount_setattr \
    move_mount_set_group \
    mseal_system_mappings \
    namespaces \
    net \
    net/mptcp \
    pidfd \
    pid_namespace \
    proc \
    ptrace \
    ptp \
    rlimits \
    rseq \
    rtc \
    sched \
    seccomp \
    signal \
    size \
    splice \
    sync \
    syscall_user_dispatch \
    sysctl \
    tc-testing \
    timens \
    timers \
    tmpfs \
    tpm2 \
    tty \
    uevent \
    user_events \
    vDSO \
    watchdog \
    zram \
"
EXTRA_OEMAKE = '\
    CROSS_COMPILE=${TARGET_PREFIX} \
    ARCH=${ARCH} \
    CC="${CC} ${DEBUG_PREFIX_MAP}" \
    AR="${AR}" \
    LD="${LD}" \
    CLANG="clang -fno-stack-protector -target ${TARGET_ARCH} ${TOOLCHAIN_OPTIONS} ${DEBUG_PREFIX_MAP} -ffile-prefix-map=${KBUILD_OUTPUT}=/usr/src/kernel -isystem ${S} -D__WORDSIZE=\'64\' -Wno-error=unused-command-line-argument" \
    DESTDIR="${D}" \
    V=1 \
'
EXTRA_OEMAKE:append:toolchain-clang = "\
    LLVM=1 CONFIG_CC_IS_GCC= CONFIG_CC_IS_CLANG=y CONFIG_CC_IMPLICIT_FALLTHROUGH= \
    HOSTCC="clang -unwindlib=libgcc -rtlib=libgcc -stdlib=libstdc++ ${BUILD_CFLAGS} ${BUILD_LDFLAGS} -Wno-error=unused-command-line-argument" \
    HOSTLD="clang ${BUILD_LDFLAGS} -unwindlib=libgcc -rtlib=libgcc -stdlib=libstdc++" \
"

CLEANBROKEN = True

# module-base exports KBUILD_OUTPUT=${STAGING_KERNEL_BUILDDIR}, which would
# make the headers and selftests build modify the shared kernel build
# artifacts while external modules are being built against them.
export KBUILD_OUTPUT = "${WORKDIR}/kbuild"
do_compile[cleandirs] += "${KBUILD_OUTPUT}"

KERNEL_SELFTEST_SRC ?= "Makefile \
                        Documentation/netlink \
                        MAINTAINERS \
                        include \
                        kernel \
                        lib \
                        tools \
                        scripts \
                        arch \
                        ${@bb.utils.filter('PACKAGECONFIG', 'mm', d)} \
                        LICENSES \
"
do_compile() {
    if [ ${@bb.utils.contains('PACKAGECONFIG', 'bpf', 'True', 'False', d)} = 'True' ]; then
    if [ ${@bb.utils.contains('DEPENDS', 'clang-native', 'True', 'False', d)} = 'False' ]; then
        bbwarn "clang >= 6.0 with bpf support is needed with kernel 4.18+ so
either install it and add it to HOSTTOOLS, or add clang-native from meta-clang to dependency"
    fi
    fi
    mkdir -p ${S}/include/config ${S}/bits
    install -Dm 0644 ${STAGING_KERNEL_BUILDDIR}/.config ${S}/include/config/auto.conf
    if [ "${SITEINFO_BITS}" != "32" ]; then
        for f in long-double endianness floatn struct_rwlock; do
            src_base="${RECIPE_SYSROOT}${includedir}/bits/${f}"
            if [ -f "${src_base}-64.h" ]; then
                src="${src_base}-64.h"
            elif [ -f "${src_base}.h" ]; then
                src="${src_base}.h"
            else
                bbwarn "Missing header for bits/${f}{-64,.h} under ${RECIPE_SYSROOT}${includedir}/bits skipped"
                continue
            fi
            install -m 0644 "${src}" "${S}/bits/${f}-32.h"
        done
    fi
    oe_runmake -C ${S} headers
    sed -i -e 's|^all: docs|all:|' ${S}/tools/testing/selftests/bpf/Makefile
    sed -i -e '/+=[[:space:]]*-mrecord-mcount/d' ${S}/Makefile
    sed -i -e '/+=[[:space:]]*-Wno-alloc-size-larger-than/d' ${S}/Makefile
    sed -i -e '/+=[[:space:]]*-Wno-alloc-size-larger-than/d' ${S}/scripts/Makefile.*

    # Add kernel headers to CFLAGS to fix PTP selftest compilation
    # Required for PTP_MASK_CLEAR_ALL and PTP_MASK_EN_SINGLE definitions
    # introduced in kernel v6.7 (commit c5a445b)
    export CFLAGS="${CFLAGS} -I${KBUILD_OUTPUT}/usr/include"

    oe_runmake -C ${S}/tools/testing/selftests TARGETS="${TEST_LIST}"
}

do_install() {
    oe_runmake -C ${S}/tools/testing/selftests INSTALL_PATH=${D}/usr/kernel-selftest TARGETS="${TEST_LIST}" install
    if [ -e ${D}/usr/kernel-selftest/bpf/test_offload.py ]; then
        sed -i -e '1s,#!.*python3,#! /usr/bin/env python3,' ${D}/usr/kernel-selftest/bpf/test_offload.py
    fi
    # net/lib installs the whole tools/net/ynl tree, including its build
    # artifacts and the bytecode from running it at build time; only the
    # python library is used at runtime.
    if [ -d ${D}/usr/kernel-selftest/net/lib/ynl ]; then
        find ${D}/usr/kernel-selftest/net/lib/ynl \( -name '*.a' -o -name '*.o' -o -name '*.d' \) -delete
        find ${D}/usr/kernel-selftest/net/lib/ynl -name __pycache__ -type d -prune -exec rm -rf {} +
    fi
    chown root:root  -R ${D}/usr/kernel-selftest
}

do_patch[prefuncs] += "copy_kselftest_source_from_kernel remove_unrelated"
python copy_kselftest_source_from_kernel() {
    sources = (d.getVar("KERNEL_SELFTEST_SRC") or "").split()
    src_dir = d.getVar("STAGING_KERNEL_DIR")
    dest_dir = d.getVar("S")
    bb.utils.mkdirhier(dest_dir)
    for s in sources:
        src = oe.path.join(src_dir, s)
        dest = oe.path.join(dest_dir, s)
        if os.path.isdir(src):
            oe.path.copytree(src, dest)
        else:
            bb.utils.copyfile(src, dest)
}

remove_unrelated() {
    if ${@bb.utils.contains('PACKAGECONFIG','bpf','true','false',d)} ; then
        test -f ${S}/tools/testing/selftests/bpf/Makefile && \
            sed -i -e 's/test_pkt_access.*$/\\/' \
                   -e 's/test_pkt_md_access.*$/\\/' \
                   -e 's/sockmap_verdict_prog.*$/\\/' \
                   ${S}/tools/testing/selftests/bpf/Makefile || \
            bberror "Your kernel is probably older than 4.10 and doesn't have tools/testing/selftests/bpf/Makefile file from https://github.com/torvalds/linux/commit/5aa5bd14c5f8660c64ceedf14a549781be47e53d, disable bpf PACKAGECONFIG"
    fi
}

do_configure[dirs] = "${S}"

PACKAGE_ARCH = "${MACHINE_ARCH}"

INHIBIT_PACKAGE_DEBUG_SPLIT = True
FILES:${PN} += "/usr/kernel-selftest"

# coreutils provides timeout(1) with --foreground, which the kselftest runner
# needs to enforce per-test timeouts; busybox has no timeout applet by default.
# mount_setattr_test creates an ext4 image with mkfs.ext4.
RDEPENDS:${PN} += "python3 perl perl-module-io-handle bash libcap libgcc coreutils e2fsprogs-mke2fs"
# The net python tests load netlink specs with the YNL library.
RDEPENDS:${PN} += "python3-pyyaml"
# Tools the net selftests use; busybox ip and ping lack most of the options
# they need.
RDEPENDS:${PN}-ptest += "bc ethtool iperf3 iproute2 iproute2-bridge iproute2-nstat \
                         iproute2-ss iproute2-tc iptables iputils-arping iputils-ping iputils-ping6 jq socat \
                         util-linux-taskset"
# Many selftests modprobe the modules they need (gpio-mockup, netdevsim, vrf,
# the tc qdiscs, classifiers and actions, ...) and fail without them.
RRECOMMENDS:${PN} += "kernel-modules"

INSANE_SKIP:${PN} += "libdir"

# A few of the selftests set compile flags that trip up the "ldflags" and
# "already-stripped" QA checks.  As this is mainly a testing package and
# not really meant for user level execution, disable these two checks.
INSANE_SKIP:${PN} += "ldflags"
INSANE_SKIP:${PN} += "already-stripped"

SECURITY_CFLAGS = ""
COMPATIBLE_HOST:libc-musl = 'null'
