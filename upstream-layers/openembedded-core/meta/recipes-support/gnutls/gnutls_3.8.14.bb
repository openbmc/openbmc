SUMMARY = "GNU Transport Layer Security Library"
DESCRIPTION = "a secure communications library implementing the SSL, \
TLS and DTLS protocols and technologies around them."
HOMEPAGE = "https://gnutls.org/"
BUGTRACKER = "https://savannah.gnu.org/support/?group=gnutls"

LICENSE = "GPL-3.0-or-later AND LGPL-2.1-or-later"
LICENSE:${PN} = "LGPL-2.1-or-later"
LICENSE:${PN}-xx = "LGPL-2.1-or-later"
LICENSE:${PN}-bin = "GPL-3.0-or-later"
LICENSE:${PN}-openssl = "GPL-3.0-or-later"

LIC_FILES_CHKSUM = "file://README.md;beginline=181;endline=205;md5=e159ff2a6e9cc95141fb0eaff733bba3 \
                    file://COPYING;md5=1ebbd3e34237af26da5dc08a4e440464 \
                    file://COPYING.LESSERv2;md5=4bf661c1e3793e55c8d1051bc5e0ae21"

DEPENDS = "nettle gmp virtual/libiconv libunistring libtasn1"

SHRT_VER = "${@d.getVar('PV').split('.')[0]}.${@d.getVar('PV').split('.')[1]}"

SRC_URI = "https://www.gnupg.org/ftp/gcrypt/gnutls/v${SHRT_VER}/gnutls-${PV}.tar.xz \
           file://arm_eabi.patch \
           file://0001-Creating-.hmac-file-should-be-excuted-in-target-envi.patch \
           file://run-ptest \
           "

SRC_URI[sha256sum] = "7e2d258071f5db9620aa7ff34259331d004f7beafa3eb18560cfaf60acfbf02a"

inherit autotools texinfo pkgconfig gettext lib_package gtk-doc ptest ptest-skip-executable

PACKAGECONFIG ??= "libidn ${@bb.utils.filter('DISTRO_FEATURES', 'seccomp', d)}"
PACKAGECONFIG:append:class-native = " p11-kit"

# You must also have CONFIG_SECCOMP enabled in the kernel for
# seccomp to work.
PACKAGECONFIG[seccomp] = "--with-libseccomp-prefix=${STAGING_DIR_HOST},ac_cv_libseccomp=no,libseccomp"
PACKAGECONFIG[libidn] = "--with-idn,--without-idn,libidn2"
PACKAGECONFIG[p11-kit] = "--with-p11-kit,--without-p11-kit,p11-kit"
PACKAGECONFIG[tpm] = "--with-tpm,--without-tpm,trousers"
PACKAGECONFIG[fips] = "--enable-fips140-mode --with-libdl-prefix=${STAGING_DIR_HOST}"
PACKAGECONFIG[dane] = "--enable-libdane,--disable-libdane,unbound"
# Certificate compression
PACKAGECONFIG[brotli] = "--with-brotli,--without-brotli,brotli"
PACKAGECONFIG[zlib] = "--with-zlib,--without-zlib,zlib"
PACKAGECONFIG[zstd] = "--with-zstd,--without-zstd,zstd"

EXTRA_OECONF = " \
    --enable-doc \
    --disable-rpath \
    --enable-openssl-compatibility \
    --with-libpthread-prefix=${STAGING_DIR_HOST}${prefix} \
    --with-librt-prefix=${STAGING_DIR_HOST}${prefix} \
    --with-default-trust-store-file=${sysconfdir}/ssl/certs/ca-certificates.crt \
"

LDFLAGS += "${@bb.utils.contains('DISTRO_FEATURES', 'ld-is-lld', ' -Wl,--undefined-version', '', d)}"

# Otherwise the tools try and use HOSTTOOLS_DIR/bash as a shell.
export POSIX_SHELL = "${base_bindir}/sh"

# Regenerate bundled m4 files from the sysroot; since 3.8.14 some are
# shipped read-only, which breaks aclocal.
do_configure:prepend() {
	for dir in ${S} ${S}/lib; do
		rm -f ${dir}/aclocal.m4 ${dir}/m4/libtool.m4 ${dir}/m4/lt*.m4 \
		      ${dir}/m4/gtk-doc.m4 ${dir}/m4/pkg.m4
	done
}

do_compile_ptest() {
    oe_runmake -C tests $(makefile-getvar ${B}/tests/Makefile check_PROGRAMS)
}

do_install_ptest() {
    install -d ${D}${PTEST_PATH}/tests
    for t in $(makefile-getvar ${B}/tests/Makefile check_PROGRAMS); do
        install ${B}/tests/$t ${D}${PTEST_PATH}/tests
    done
}

do_install:append:class-target() {
        if ${@bb.utils.contains('PACKAGECONFIG', 'fips', 'true', 'false', d)}; then
          install -d ${D}${bindir}/bin
          ${B}/libtool --mode=install install -m 0755 ${B}/lib/fipshmac ${D}/${bindir}/
        fi
}

PTEST_SKIP_EXECUTABLE_BASEDIR = "${PTEST_PATH}/tests"

# Need test data files from the source tree
PTEST_SKIP_EXECUTABLE[handshake-large-cert] = "Needs test data files"
PTEST_SKIP_EXECUTABLE[id-on-xmppAddr] = "Needs test data files"
PTEST_SKIP_EXECUTABLE[mini-x509-cas] = "Needs test data files"
PTEST_SKIP_EXECUTABLE[pkcs12_simple] = "Needs test data files"
PTEST_SKIP_EXECUTABLE[psk-file] = "Needs test data files"
PTEST_SKIP_EXECUTABLE[rawpk-api] = "Needs test data files"
PTEST_SKIP_EXECUTABLE[set_pkcs12_cred] = "Needs test data files"
PTEST_SKIP_EXECUTABLE[system-prio-file] = "Needs test data files"
PTEST_SKIP_EXECUTABLE[x509cert-tl] = "Needs test data files"

# Only run upstream from wrapper scripts
PTEST_SKIP_EXECUTABLE[compress-cert-conf] = "Needs a wrapper script and brotli"
PTEST_SKIP_EXECUTABLE[protocol-set-allowlist] = "Needs a wrapper script"
PTEST_SKIP_EXECUTABLE[system-override-curves-allowlist] = "Needs a wrapper script"
PTEST_SKIP_EXECUTABLE[system-override-hash] = "Needs a wrapper script"
PTEST_SKIP_EXECUTABLE[system-override-sig] = "Needs a wrapper script"
PTEST_SKIP_EXECUTABLE[system-override-sig-tls] = "Needs a wrapper script"

# Long run time [YOCTO #16162]
PTEST_SKIP_EXECUTABLE[dtls-stress] = "Long run time"
PTEST_SKIP_EXECUTABLE[mini-dtls-hello-verify-48] = "Long run time"
PTEST_SKIP_EXECUTABLE[tls12-ffdhe] = "Long run time"

# Over 60s each under QEMU on riscv64 [YOCTO #16162]
PTEST_SKIP_EXECUTABLE[dtls-rehandshake-anon] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"
PTEST_SKIP_EXECUTABLE[dtls-rehandshake-cert] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"
PTEST_SKIP_EXECUTABLE[dtls-rehandshake-cert-2] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"
PTEST_SKIP_EXECUTABLE[mini-loss-time] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"
PTEST_SKIP_EXECUTABLE[mini-record-2] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"
PTEST_SKIP_EXECUTABLE[record-retvals] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"
PTEST_SKIP_EXECUTABLE[rng-op-key] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"
PTEST_SKIP_EXECUTABLE[rng-op-nonce] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"
PTEST_SKIP_EXECUTABLE[rng-op-random] = "${@ptest_skip_executable_if('riscv64', 'Too slow on riscv64', d)}"

PACKAGES =+ "${PN}-dane ${PN}-openssl ${PN}-xx ${PN}-fips"

FILES:${PN}-dev += "${bindir}/gnutls-cli-debug"

FILES:${PN}-dane = "${libdir}/libgnutls-dane.so.*"
FILES:${PN}-openssl = "${libdir}/libgnutls-openssl.so.*"
FILES:${PN}-xx = "${libdir}/libgnutlsxx.so.*"
FILES:${PN}-fips = "${bindir}/fipshmac"

RDEPENDS:${PN}-ptest += "python3"

BBCLASSEXTEND = "native nativesdk"

pkg_postinst_ontarget:${PN}-fips () {
    if test -x ${bindir}/fipshmac
    then
        mkdir -p ${sysconfdir}/gnutls
        touch ${sysconfdir}/gnutls/config
        ${bindir}/fipshmac ${libdir}/libgnutls.so.30.*.* > ${libdir}/.libgnutls.so.30.hmac
        ${bindir}/fipshmac ${libdir}/libnettle.so.8.* > ${libdir}/.libnettle.so.8.hmac
        ${bindir}/fipshmac ${libdir}/libgmp.so.10.*.* > ${libdir}/.libgmp.so.10.hmac
        ${bindir}/fipshmac ${libdir}/libhogweed.so.6.* > ${libdir}/.libhogweed.so.6.hmac
    fi
}

CVE_STATUS[CVE-2023-0361] = "fixed-version: fixed in version 3.8.0"
CVE_STATUS[CVE-2025-32989] = "fixed-version: fixed in version 3.8.10"
CVE_STATUS[CVE-2025-32990] = "fixed-version: fixed in version 3.8.10"
CVE_STATUS[CVE-2026-1584] = "fixed-version: fixed in version 3.8.12"
CVE_STATUS[CVE-2026-42009] = "fixed-version: fixed in version 3.8.13"
CVE_STATUS[CVE-2026-42010] = "fixed-version: fixed in version 3.8.13"
