SUMMARY = "nanomsg socket library"
DESCRIPTION = "nanomsg is a socket library that provides several common \
communication patterns. It aims to make the networking layer fast, scalable, \
and easy to use. Implemented in C, it works on a wide range of operating \
systems with no further dependencies."
HOMEPAGE = "https://nanomsg.org/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://COPYING;md5=587b3fd7fd291e418ff4d2b8f3904755"

SECTION = "libs/networking"

SRC_URI = "git://github.com/nanomsg/nanomsg.git;protocol=https;branch=master;tag=${PV} \
           file://run-ptest \
          "

SRCREV = "73e89d2ca28d11cbd39bb15e8d2e1edeb7eec68a"

inherit cmake pkgconfig ptest

# nanomsg documentation generation requires asciidoctor,
# not asciidoc, and currently there's no asciidoctor-native
# recipe anywhere in openembedded-core or meta-openembedded
EXTRA_OECMAKE = " -DNN_ENABLE_DOC=OFF \
                  ${@'-DNN_TESTS=ON' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''} \
                "

# we don't want nanomsg-tools to be renamed to libnanomsg-tools
DEBIAN_NOAUTONAME:${PN}-tools = True

do_install_ptest(){
    install -d ${D}/${PTEST_PATH}/tests
    find ${B} -maxdepth 1 -type f -executable \
        ! -name "*_lat" \
        ! -name "*_thr" \
        ! -name "nanocat" \
        ! -name "libnanomsg.so*" \
        -exec install {} ${D}${PTEST_PATH}/tests/ \;
}

PACKAGES =+ "${PN}-tools"
FILES:${PN}-tools = "${bindir}/*"
