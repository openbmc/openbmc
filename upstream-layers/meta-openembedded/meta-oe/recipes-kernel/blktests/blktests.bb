SUMMARY = "Linux kernel block layer testing framework"
DESCRIPTION = "blktests is a test framework for the Linux kernel block layer and storage stack. It is inspired by the xfstests filesystem testing framework."
DEPENDS = "gnutls keyutils glib-2.0 libnl"
RDEPENDS:${PN} += " bash coreutils gawk util-linux fio"
LICENSE = "GPL-3.0-or-later"
LIC_FILES_CHKSUM = "file://LICENSES/GPL-3.0;md5=d32239bcb673463ab874e80d47fae504"

SRCREV = "de6b6b785ce640f0ca830855ce9a5d36f4a48fc8"
SRC_URI = " \
	git://github.com/osandov/blktests.git;branch=master;protocol=https \
	"

# Upstream has no release tags, so check master for new commits
UPSTREAM_CHECK_COMMITS = True


inherit autotools-brokensep

do_configure[noexec] = True

FILES:${PN} = "/usr/blktests/*"
