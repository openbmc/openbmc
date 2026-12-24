require cim-schema.inc

LICENSE = "LicenseRef-DMTF"

RCONFLICTS:${PN} = "cim-schema-exper"

SRC_URI = "https://dmtf.org/sites/default/files/cim/cim_schema_v${@d.getVar('PV').replace('.', '')}/cim_schema_${PV}Final-MOFs.zip;subdir=${BP} \
    file://LICENSE \
"
SRC_URI[sha256sum] = "d9404fb8204e718da4b7e6a9216127b0f213b6caaed6d617e8f1cf3134c098ec"
LIC_FILES_CHKSUM = "file://${UNPACKDIR}/LICENSE;md5=eecc6f71a56ff3caf17f15bf7aeac7b4"

do_install() {
    install -d -m 0755 ${D}${datadir}/mof/cimv${PV}/
    install -d -m 0755 ${D}${datadir}/doc/cim-schema-${PV}
    install -m 644 ${UNPACKDIR}/LICENSE ${D}${datadir}/doc/cim-schema-${PV}

    cp -R --no-dereference --preserve=mode,links -v ${S}/* ${D}${datadir}/mof/cimv${PV}/
    chown -R root:root ${D}${datadir}/mof/cimv${PV}/
    for i in `find ${D}${datadir}/mof/cimv${PV} -name "*.mof"`; do
        sed -i -e 's/\r//g' $i
    done
    ln -s cimv${PV} ${D}${datadir}/mof/cim-current
    ln -s cim_schema_${PV}.mof ${D}${datadir}/mof/cim-current/CIM_Schema.mof
}

FILES:${PN} = "${datadir}/mof/* ${datadir}/doc/*"
FILES:${PN}-doc = ""
