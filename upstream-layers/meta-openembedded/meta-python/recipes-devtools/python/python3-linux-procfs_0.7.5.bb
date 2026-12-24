DESCRIPTION = "Python classes to extract information from the Linux kernel /proc files."
HOMEPAGE = "https://git.kernel.org/pub/scm/libs/python/python-linux-procfs/python-linux-procfs.git/"
SECTION = "devel/python"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=6a6855782848d572347212f667a2d637"

SRC_URI = "git://git.kernel.org/pub/scm/libs/python/python-linux-procfs/python-linux-procfs.git;protocol=https;branch=main;tag=v${PV}"
SRCREV = "26e24d3d9188929bf3d4ac92f75f822f161f6574"

UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>\d+(\.\d+)+)$"

inherit python_setuptools_build_meta
