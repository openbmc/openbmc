require glibc-common.inc

LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/GPL-2.0-only;md5=801f80980d171dd6425610833a22dbe6 \
                     file://${COMMON_LICENSE_DIR}/LGPL-2.1-only;md5=1a6d268fd218675ffea8be556788b780"

deltask do_fetch
deltask do_unpack
deltask do_patch
do_configure[noexec] = True
do_compile[noexec] = True

do_install[depends] += "virtual/${MLPREFIX}libc:do_stash_locale"
