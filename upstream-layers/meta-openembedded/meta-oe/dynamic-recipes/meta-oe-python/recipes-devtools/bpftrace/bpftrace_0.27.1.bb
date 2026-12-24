SUMMARY = "bpftrace"
HOMEPAGE = "https://github.com/iovisor/bpftrace"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57"

DEPENDS += "gzip-native \
            elfutils \
            bpftool-native \
            bcc \
            libcereal \
            libbpf \
            xxd-native \
            "
DEPENDS += "${@'pahole-native llvm-native zip-native' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''}"

SRC_URI = "git://github.com/iovisor/bpftrace;branch=release/0.27.x;protocol=https;tag=v${PV} \
           file://run-ptest \
           file://0001-cmake-BuildBPF.cmake-introduce-DEBUG_PREFIX_MAP.patch \
           file://0003-cmake-BuildBPF.cmake-link-data-source-binary-without.patch \
           file://0001-tests-pass-C-linker-flags-and-sysroot-to-raw-compile.patch \
           file://0006-tests-do-not-embed-build-paths-in-split-DWARF-test-pr.patch \
           file://0007-tests-testprogs-define-_GNU_SOURCE-for-pthread_setn.patch \
           file://0008-tests-look-up-the-dwarf_origin-fixture-relative-to-t.patch \
"
SRCREV = "24e9fe60faffcbed50b44428067fcd9b03770584"

inherit bash-completion cmake ptest pkgconfig

export DEBUG_PREFIX_MAP

# cmake/BuildBPF.cmake compiles the BPF data source with the plain gcc it finds
# in PATH, i.e. the build host's compiler (see its own commentary for why it has
# to be gcc), and 0001-cmake-BuildBPF.cmake-introduce-DEBUG_PREFIX_MAP.patch
# hands it DEBUG_PREFIX_MAP so the embedded objects do not leak build paths.
# -fcanon-prefix-map, which DEBUG_PREFIX_MAP_EXTRA adds for the gcc toolchain,
# only exists in GCC >= 13: the target compiler always has it, the build host's
# gcc may not, and then the build dies with
#   gcc: error: unrecognized command-line option '-fcanon-prefix-map'
# The -ffile-prefix-map= rewrites are all this needs, so drop the extra.
DEBUG_PREFIX_MAP:remove = "-fcanon-prefix-map"

PACKAGECONFIG ?= " \
        ${@'tests' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''} \
        ${@bb.utils.contains("DISTRO_FEATURES", "systemd", "systemd", "", d)} \
        "

PACKAGECONFIG[tests] = "-DBUILD_TESTING=ON,-DBUILD_TESTING=OFF,gtest"
PACKAGECONFIG[systemd] = "-DENABLE_SYSTEMD=ON,-DENABLE_SYSTEMD=OFF,systemd"

do_install_ptest() {
    if [ -e ${B}/tests/bpftrace_test ]; then
        install -Dm 755 ${B}/tests/bpftrace_test ${D}${PTEST_PATH}/tests/bpftrace_test
        cp -rf ${B}/tests/runtime ${D}${PTEST_PATH}/tests
        cp -rf ${B}/tests/test* ${D}${PTEST_PATH}/tests
        install -Dm 755 ${B}/tests/data/dwarf_origin ${D}${PTEST_PATH}/tests/data/dwarf_origin
    fi
    for f in testlibs/cmake_install.cmake \
             testprogs/cmake_install.cmake \
             testlibs/CTestTestfile.cmake \
             testprogs/CTestTestfile.cmake
    do
        sed -i -e 's|${STAGING_BINDIR_TOOLCHAIN}/||' ${D}${libdir}/bpftrace/ptest/tests/$f
        sed -i -e 's|${S}/||' ${D}${libdir}/bpftrace/ptest/tests/$f
        sed -i -e 's|${B}/||' ${D}${libdir}/bpftrace/ptest/tests/$f
    done
}

do_install_ptest:powerpc64() {
}

do_install_ptest:powerpc64le() {
}

EXTRA_OECMAKE = " \
    -DCMAKE_ENABLE_EXPORTS=1 \
    -DCMAKE_BUILD_TYPE=Release \
    -DUSE_SYSTEM_BPF_BCC=ON \
    -DUSE_SYSTEM_LIBBPF=ON \
    -DENABLE_MAN=OFF \
"

PACKAGES:remove:powerpc64 = "${PN}-ptest"
PACKAGES:remove:powerpc64le = "${PN}-ptest"

RDEPENDS:${PN}-ptest += "bash bpftool python3"

COMPATIBLE_HOST = "(x86_64.*|aarch64.*|powerpc64.*|riscv64.*)-linux"

INHIBIT_PACKAGE_STRIP_FILES += "\
    ${PKGD}${PTEST_PATH}/tests/testprogs/uprobe_test \
"

WARN_QA:append = "${@' buildpaths' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''}"
ERROR_QA:remove = "${@'buildpaths' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''}"
