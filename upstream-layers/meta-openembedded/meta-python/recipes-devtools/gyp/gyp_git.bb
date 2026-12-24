DESCRIPTION = "GYP is a Meta-Build system: a build system that generates other build systems."
HOMEPAGE = "https://gyp.gsrc.io/"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=ab828cb8ce4c62ee82945a11247b6bbd"
SECTION = "devel"

SRC_URI = "git://chromium.googlesource.com/external/gyp;protocol=https;branch=master \
           "
SRCREV = "1615ec326858f8c2bd8f30b3a86ea71830409ce4"

PV = "0.1+git"

UPSTREAM_CHECK_COMMITS = True

inherit setuptools3

BBCLASSEXTEND = "native nativesdk"
