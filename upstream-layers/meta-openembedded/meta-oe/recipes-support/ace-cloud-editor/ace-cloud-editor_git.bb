DESCRIPTION = "Ace is a code editor written in JavaScript."
SUMMARY = "Ace is a code editor written in JavaScript. This repository has only generated files"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=794d11c5219c59c9efa2487c2b4066b2"

SRC_URI = "git://github.com/ajaxorg/ace-builds.git;protocol=https;branch=master"

PV = "02.07.17+git"
SRCREV = "c9ea63c0a0a436fbb477c918d6736644f77cab9f"

# Upstream tags are v<major>.<minor>.<micro> (currently v1.44.0), which cannot be
# compared with this recipe's zero-padded date-like PV, so track commits instead.
UPSTREAM_CHECK_COMMITS = True

FILES:${PN} = "${datadir}/ace-builds"


DEPENDS += "rsync-native"

do_install () {
    install -d ${D}/${datadir}/ace-builds/src-noconflict
    rsync -r --exclude=".*" ${S}/src-noconflict/* ${D}/${datadir}/ace-builds/src-noconflict
}

