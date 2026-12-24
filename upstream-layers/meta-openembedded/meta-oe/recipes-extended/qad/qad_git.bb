SUMMARY = "Simple, REST-API compliant daemon for automated testing"
DESCRIPTION = " This is a simple, REST-API compliant daemon which makes \
automated testing on hardware possible by removing the need for physical \
intervention as Q.A.D allows inputs to be injected via http/https requests. \
This both eliminates the need to physically interact with the rig and allows \
for tasks to be carried out entirely automatically."

LICENSE = "GPL-2.0-or-later AND MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=402cce7fbcb6ea9ab5a0378dd7f40806 \
                    file://openqa/COPYING;md5=b234ee4d69f5fce4486a80fdaf4a4263 \
                    file://src/cjson/LICENSE;md5=218947f77e8cb8e2fa02918dc41c50d0 \
                   "
SRC_URI = "git://gitlab.com/CodethinkLabs/qad/qad;branch=main;protocol=https;name=qad \
           git://github.com/DaveGamble/cJSON.git;branch=master;protocol=https;name=cjson;destsuffix=${BB_GIT_DEFAULT_DESTSUFFIX}/src/cjson \
           git://github.com/COVESA/wayland-ivi-extension.git;branch=master;protocol=https;name=ivi;destsuffix=${BB_GIT_DEFAULT_DESTSUFFIX}/src/wayland-ivi-extension \
"

# Submodules listed in .gitmodules, at the revisions qad pins
SRCREV_qad = "e70b84fd915a8bfec5fd00d298892f33bb4230eb"
# v1.7.16
SRCREV_cjson = "cb8693b058ba302f4829ec6d03f609ac6f848546"
# 2.3.1
SRCREV_ivi = "469400ad40a3b4fbd2b61c9a092d8f30ed3fcb33"
SRCREV_FORMAT = "qad"

# Upstream repo does not tag
UPSTREAM_CHECK_COMMITS = True

PV = "0.0+git"

DEPENDS = "libmicrohttpd libdrm libpng"

FILES:${PN} += "qad"
inherit meson pkgconfig

EXTRA_OEMESON += "-Dstatic=false"

do_install () {
    install -d ${D}${bindir}
    install -p -m 755 qad ${D}${bindir}/
}
