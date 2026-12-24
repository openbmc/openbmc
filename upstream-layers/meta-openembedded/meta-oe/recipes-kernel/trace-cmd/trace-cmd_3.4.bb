SUMMARY = "User-space front-end command-line tool for ftrace"
HOMEPAGE = "https://www.trace-cmd.org/"

LICENSE = "GPL-2.0-only AND LGPL-2.1-only"
LIC_FILES_CHKSUM = " \
    file://LICENSES/GPL-2.0;md5=e6a75371ba4d16749254a51215d13f97 \
    file://LICENSES/LGPL-2.1;md5=b370887980db5dd40659b50909238dbd \
    "

SRC_URI = "git://git.kernel.org/pub/scm/utils/trace-cmd/trace-cmd.git;branch=master;protocol=https \
           file://0001-Do-not-emit-useless-rpath.patch"
SRCREV = "3ce20923b3efa60d417da7acc8a327615fbd1419"
UPSTREAM_CHECK_GITTAGREGEX = "^trace-cmd-v(?P<pver>\d+(\.\d+)+)$"


DEPENDS += "libtraceevent libtracefs zstd xmlto-native asciidoc-native swig-native bison-native flex-native"

inherit pkgconfig bash-completion

TARGET_CC_ARCH += "${LDFLAGS}"

do_compile() {
        oe_runmake libdir_relative=${BASELIB} libs
        oe_runmake libdir_relative=${BASELIB} all
}

do_install() {
       oe_runmake libdir_relative=${baselib} etcdir=${sysconfdir} pkgconfig_dir=${libdir}/pkgconfig DESTDIR=${D} install install_libs
       # Because makefile uses cp instead of install we need to change owner of files
       chown -R root:root ${D}${libdir}
}
