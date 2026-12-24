SUMMARY = "Application to verify operation of serial ports"
HOMEPAGE = "https://github.com/nsekhar/serialcheck"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=b234ee4d69f5fce4486a80fdaf4a4263"

SRC_URI = " \
    git://github.com/nsekhar/serialcheck.git;branch=master;protocol=https \
"

SRCREV = "ebc86844b2db5fcc6a07958b6192650f989d0cd5"
# Upstream repo has no tags/releases; track commits.
UPSTREAM_CHECK_COMMITS = True


inherit autotools

DEPENDS:append:libc-musl = " argp-standalone"
EXTRA_OEMAKE:append:libc-musl = " LIBS='-largp'"

PACKAGE_BEFORE_PN += "${PN}-stats"

do_install() {
    install -d ${D}${bindir}
    install ${B}/serialcheck ${D}${bindir}
    install ${B}/serialstats ${D}${bindir}
    install -d ${D}${docdir}/${BP}
    install ${S}/README ${D}${docdir}/${BP}
}

FILES:${PN}-stats = "${bindir}/serialstats"

BBCLASSEXTEND = "nativesdk"
