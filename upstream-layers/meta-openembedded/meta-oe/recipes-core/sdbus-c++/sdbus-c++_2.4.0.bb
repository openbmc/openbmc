SUMMARY = "sdbus-c++"
DESCRIPTION = "High-level C++ D-Bus library designed to provide easy-to-use yet powerful API in modern C++"

SECTION = "libs"

LICENSE = "LGPL-2.1-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=1803fa9c2c3ce8cb06b4861d75310742"

inherit cmake pkgconfig systemd ptest

PACKAGECONFIG ??= "${@bb.utils.contains('DISTRO_FEATURES', 'systemd', 'with-external-libsystemd', 'with-builtin-libsystemd', d)} \
                   ${@'with-tests' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''}"
PACKAGECONFIG[with-builtin-libsystemd] = ",,sdbus-c++-libsystemd,libcap,basu"
PACKAGECONFIG[with-external-libsystemd] = ",,systemd,libsystemd"
PACKAGECONFIG[with-tests] = "-DSDBUSCPP_BUILD_TESTS=ON -DSDBUSCPP_INSTALL_TESTS=ON -DSDBUSCPP_TESTS_INSTALL_PATH=${PTEST_PATH},-DSDBUSCPP_BUILD_TESTS=OFF,googletest gmock"

DEPENDS += "expat"

SRCREV = "83c6786e843795bef1667c178fd387cdafbc5d84"
SRC_URI = "git://github.com/Kistler-Group/sdbus-cpp.git;protocol=https;branch=master;tag=v${PV} \
           file://0001-test-Fix-error-factory-test-for-musl-libc-compatibil.patch \
           file://0004-test-complete-awaitable-test-tasks-only-after-final-.patch \
           file://0005-test-pass-1000-ms-to-the-operations-that-must-time-o.patch \
           file://run-ptest"

UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>\d+(\.\d+)+)$"

EXTRA_OECMAKE = "-DSDBUSCPP_BUILD_CODEGEN=OFF \
                 -DSDBUSCPP_BUILD_DOCS=ON \
                 -DSDBUSCPP_BUILD_DOXYGEN_DOCS=OFF"


# Link libatomic on architectures without 64bit atomics fixes
# libsdbus-c++.so.1.1.0: undefined reference to `__atomic_load_8'
LDFLAGS:append:mips = " -Wl,--no-as-needed -latomic -Wl,--as-needed"
LDFLAGS:append:powerpc = " -Wl,--no-as-needed -latomic -Wl,--as-needed"
LDFLAGS:append:riscv32 = " -Wl,--no-as-needed -latomic -Wl,--as-needed"

do_install:append() {
    if ! ${@'true' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else 'false'}; then
        rm -rf ${D}${sysconfdir}/dbus-1
    fi
}

do_install_ptest() {
    DESTDIR='${D}' cmake_runcmake_build --target tests/install
}

FILES:${PN}-ptest =+ "${sysconfdir}/dbus-1/system.d/"
FILES:${PN}-dev += "${bindir}/sdbus-c++-xml2cpp"

RDEPENDS:${PN}-ptest += "${VIRTUAL-RUNTIME_dbus}"
# It adds -isystem which is spurious, no idea where it gets it from
CCACHE_DISABLE = True
