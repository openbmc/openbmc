SUMMARY = "Python library used to interact with Git repositories"
DESCRIPTION = "GitPython provides object model read and write access to \
a git repository. Access repository information conveniently, alter the \
index directly, handle remotes, or go down to low-level object database \
access with big-files support."
HOMEPAGE = "http://github.com/gitpython-developers/GitPython"
SECTION = "devel/python"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=5279a7ab369ba336989dcf2a107e5c8e"

PYPI_PACKAGE = "GitPython"

CVE_PRODUCT = "gitpython_project:gitpython"

inherit pypi python_setuptools_build_meta

SRC_URI += "file://CVE-2026-42284.patch \
           file://CVE-2026-42215_p1.patch \
           file://CVE-2026-42215_p2.patch \
           file://CVE-2026-44243_p1.patch \
           file://CVE-2026-44243_p2.patch \
           file://CVE-2026-44244_p1.patch \
           file://CVE-2026-44244_p2.patch \
           file://CVE-2026-67326.patch \
           file://CVE-2026-69097.patch \
           "
SRC_URI[sha256sum] = "35f314a9f878467f5453cc1fee295c3e18e52f1b99f10f6cf5b1682e968a9e7c"

DEPENDS += " python3-gitdb"

RDEPENDS:${PN} += " \
                   python3-datetime \
                   python3-gitdb \
                   python3-io \
                   python3-logging \
                   python3-math \
                   python3-netclient \
                   python3-stringold \
                   python3-unittest \
                   python3-unixadmin \
                   git \
"

BBCLASSEXTEND = "native nativesdk"
