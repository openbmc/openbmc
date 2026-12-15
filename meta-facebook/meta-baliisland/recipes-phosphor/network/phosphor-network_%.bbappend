FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

PACKAGECONFIG:append = " sync-mac"
EXTRA_OEMESON:append = " -Dforce-sync-mac=true"

SRC_URI:append = " \
    file://config.json \
    "

FILES:${PN}:append = " \
    ${datadir}/network/config.json \
    "

do_install:append() {
    install -d ${D}${datadir}/network/
    install -m 0644 ${UNPACKDIR}/config.json ${D}${datadir}/network/
}

