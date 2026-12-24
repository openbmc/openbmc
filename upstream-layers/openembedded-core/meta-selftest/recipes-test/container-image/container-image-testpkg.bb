LICENSE = "MIT"

INHIBIT_DEFAULT_DEPS = True

do_install:append() {
    install -d ${D}${bindir}
    touch ${D}${bindir}/theapp
}
