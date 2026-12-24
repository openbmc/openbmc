SUMMARY = "Fixed-point decoder"
DESCRIPTION = "tremor is a fixed point implementation of the vorbis codec."
SECTION = "libs"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://COPYING;md5=db1b7a668b2a6f47b2af88fb008ad555 \
                    file://os.h;beginline=3;endline=14;md5=5c0af5e1bedef3ce8178c89f48cd6f1f"
DEPENDS = "libogg"

SRC_URI = "git://gitlab.xiph.org/xiph/tremor.git;protocol=https;branch=master \
           file://tremor-arm-thumb2.patch \
"
SRCREV = "820fb3237ea81af44c9cc468c8b4e20128e3e5ad"

UPSTREAM_CHECK_COMMITS = True


inherit autotools pkgconfig

EXTRA_OECONF = "--enable-shared"

do_configure:prepend() {
    # Not implemented by tremor, lld fails when the version script names them
    sed -i -e '/vorbis_comment_add/d' ${S}/Version_script.in
}

ARM_INSTRUCTION_SET = "arm"
