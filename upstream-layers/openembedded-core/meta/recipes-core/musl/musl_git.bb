# Copyright (C) 2014 Khem Raj <raj.khem@gmail.com>
# Released under the MIT license (see COPYING.MIT for the terms)

require musl.inc
inherit linuxloader multilib_header

SRCREV = "7813e9119eb5fe681b6750b8a033a0490bca0941"

BASEVER = "1.2.6"

PV = "${BASEVER}+git"

SRC_URI = "git://git.musl-libc.org/git/musl;protocol=https;branch=master \
           file://0001-Make-dynamic-linker-a-relative-symlink-to-libc.patch \
           file://0002-ldso-Use-syslibdir-and-libdir-as-default-pathes-to-l.patch \
           file://0003-tools-version.sh-fall-back-to-VERSION-when-git-descr.patch \
           file://0004-math-enable-FENV_ACCESS-in-expm1-expm1f-hypot-and-hy.patch \
           file://0005-math-disable-FP-contraction-in-jn.c.patch \
           file://0006-time-use-first-time-type-before-the-first-transition.patch \
           file://ldd \
          "

PROVIDES += "virtual/libc virtual/libiconv virtual/libintl virtual/crypt"

DEPENDS = "virtual/cross-binutils \
           virtual/cross-cc \
           libgcc-initial \
           linux-libc-headers \
           bsd-headers \
           libssp-nonshared \
          "
GLIBC_LDSO = "${@get_glibc_loader(d)}"
MUSL_LDSO_ARCH = "${@get_musl_loader_arch(d)}"
MUSL_GETLOADER = "${@get_musl_loader(d)}"
RTLDLIST = "${@oe.utils.all_multilib_tune_values(d, 'MUSL_GETLOADER')}"
RTLDLIST[vardepvalue] = "${RTLDLIST}"

export CROSS_COMPILE = "${TARGET_PREFIX}"

LDFLAGS += "-Wl,-soname,libc.so"

# When compiling for Thumb or Thumb2, frame pointers _must_ be disabled since the
# Thumb frame pointer in r7 clashes with musl's use of inline asm to make syscalls
# (where r7 is used for the syscall NR). In most cases, frame pointers will be
# disabled automatically due to the optimisation level, but append an explicit
# -fomit-frame-pointer to handle cases where optimisation is set to -O0 or frame
# pointers have been enabled by -fno-omit-frame-pointer earlier in CFLAGS, etc.
CFLAGS:append:arm = " ${@bb.utils.contains('TUNE_CCARGS', '-mthumb', '-fomit-frame-pointer', '', d)}"

CONFIGUREOPTS = " \
    --prefix=${prefix} \
    --exec-prefix=${exec_prefix} \
    --bindir=${bindir} \
    --libdir=${libdir} \
    --includedir=${includedir} \
    --syslibdir=${nonarch_base_libdir} \
"

# The fallback search path of patch 0002 follows base_libdir, as the .path
# file does. --syslibdir only says where the dynamic linker goes.
EXTRA_OEMAKE += "baselibdir=${base_libdir}"

do_configure() {
	${S}/configure ${CONFIGUREOPTS}
}

do_compile() {
	oe_runmake
}

do_install() {
	oe_runmake install DESTDIR='${D}'
	install -d ${D}${bindir} ${D}${sysconfdir}
        echo "${base_libdir}" > ${D}${sysconfdir}/ld-musl-${MUSL_LDSO_ARCH}.path
        echo "${libdir}" >> ${D}${sysconfdir}/ld-musl-${MUSL_LDSO_ARCH}.path
	rm -f ${D}${bindir}/ldd ${D}${GLIBC_LDSO}
	install -m 0755 ${UNPACKDIR}/ldd ${D}${bindir}/ldd
	sed -i -e 's#@RTLDLIST@#${RTLDLIST}#' ${D}${bindir}/ldd
	musl_multilib_bits
}

musl_multilib_bits () {
	for h in ${D}${includedir}/bits/*.h; do
		oe_multilib_header bits/${h##*/}
	done
}

PACKAGES =+ "ldd"

FILES:ldd = "${bindir}/ldd"
FILES:${PN} += "${nonarch_base_libdir}/ld-musl-${MUSL_LDSO_ARCH}.so.1 ${sysconfdir}/ld-musl-${MUSL_LDSO_ARCH}.path"
FILES:${PN}-staticdev = "${libdir}/libc.a"
FILES:${PN}-dev =+ "${libdir}/libcrypt.a ${libdir}/libdl.a ${libdir}/libm.a \
                    ${libdir}/libpthread.a ${libdir}/libresolv.a \
                    ${libdir}/librt.a ${libdir}/libutil.a ${libdir}/libxnet.a \
                   "

RDEPENDS:${PN}-dev += "linux-libc-headers-dev bsd-headers-dev libssp-nonshared-staticdev"
RPROVIDES:${PN}-dev += "libc-dev virtual-libc-dev"
RPROVIDES:${PN} += "rtld(GNU_HASH)"

LEAD_SONAME = "libc.so"
INSANE_SKIP:${PN}-dev = "staticdev"
INSANE_SKIP:${PN} = "libdir"

# Avoid loop dependencies between /bin/sh and libc.so
SKIP_LDCONFIG_POSTINST_FRAGMENT:${PN} = True
do_package[vardeps] += "SKIP_LDCONFIG_POSTINST_FRAGMENT:${PN}"

UPSTREAM_CHECK_COMMITS = True
