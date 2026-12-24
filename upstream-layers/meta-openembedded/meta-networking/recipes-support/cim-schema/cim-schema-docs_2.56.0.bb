require cim-schema.inc

SECTION = "doc"

LICENSE = "LicenseRef-DMTF"

SRC_URI = "https://dmtf.org/sites/default/files/cim/cim_schema_v${@d.getVar('PV').replace('.', '')}/cim_schema_${PV}Final-Doc.zip;subdir=${BP} \
           file://LICENSE \
          "
SRC_URI[sha256sum] = "1ed1ffee8e131dc06914b302c7d6753abc3205bb4d2047d428f1a1a2aeee7347"
LIC_FILES_CHKSUM = "file://${UNPACKDIR}/LICENSE;md5=eecc6f71a56ff3caf17f15bf7aeac7b4"

do_install() {
        install -d -m 0755 ${D}${datadir}/doc/cim-schema-${PV}-docs
        cp -R --no-dereference --preserve=mode,links -v ${S}/* ${D}${datadir}/doc/cim-schema-${PV}-docs
}

FILES:${PN} = "${datadir}/doc/*"
FILES:${PN}-doc = ""
