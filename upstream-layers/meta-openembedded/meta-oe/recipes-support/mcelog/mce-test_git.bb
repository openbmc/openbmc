#
# Copyright (C) 2012 Wind River Systems, Inc.
#
SUMMARY = "MCE test suite"

DESCRIPTION = "The MCE test suite is a collection of tools and test scripts for \
testing the Linux RAS related features, including CPU/Memory error \
containment and recovery, ACPI/APEI support etc."

LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=0636e73ff0215e8d672dc4c32c317bb3"

SRC_URI = "git://git.kernel.org/pub/scm/utils/cpu/mce/mce-test.git;protocol=https;branch=master \
    file://makefile-remove-ldflags.patch \
"
SRCREV = "32b92b80362f41fef065730500c139914f3a29cf"
PV = "20230601+git"

# Upstream has a single ancient tag (v1.0) which is older than the snapshot
# date used as PV, so tag-based checking cannot work; track commits instead.
UPSTREAM_CHECK_COMMITS = True

RDEPENDS:${PN} = "mcelog mce-inject dialog bash"

COMPATIBLE_HOST = '(i.86|x86_64).*-linux'


EXTRA_OEMAKE += "CFLAGS='${CFLAGS}'"

do_install:append(){
   install -d ${D}/opt/mce-test
   cp -rf ${S}/* ${D}/opt/mce-test/
}

FILES:${PN} += "/opt"
