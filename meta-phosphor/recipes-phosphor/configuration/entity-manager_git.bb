SUMMARY = "Entity Manager"
DESCRIPTION = "Entity Manager provides d-bus configuration data \
and configures system sensors"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENCE;md5=a6a4edad4aed50f39a66d098d74b265b"
DEPENDS = " \
    boost \
    dbus \
    libxml2 \
    nlohmann-json \
    phosphor-dbus-interfaces \
    phosphor-logging \
    sdbusplus \
    valijson \
    zlib \
"
SRCREV = "53283bf916b25564818416ec5264749501923684"
PACKAGECONFIG ??= "ipmi-fru gpio-presence"

PACKAGECONFIG[dts-vpd] = "-Ddevicetree-vpd=true, -Ddevicetree-vpd=false"
PACKAGECONFIG[gpio-presence] = "-Dgpio-presence=true, -Dgpio-presence=false, libgpiod"
PACKAGECONFIG[ipmi-fru] = "-Dfru-device=true, -Dfru-device=false, i2c-tools"
PACKAGECONFIG[validate-json] = "\
    -Dvalidate-json=true, \
    -Dvalidate-json=false, \
    ${PYTHON_PN}-jsonschema-native ${PYTHON_PN}-referencing nlohmann-json-native valijson-native"
PV = "0.1+git${SRCPV}"

SRC_URI = "git://github.com/openbmc/entity-manager.git;branch=master;protocol=https"

SYSTEMD_PACKAGES = "${PN} ${EXTRA_ENTITY_MANAGER_PACKAGES}"
SYSTEMD_SERVICE:${PN} = "xyz.openbmc_project.EntityManager.service"
SYSTEMD_SERVICE:fru-device = "xyz.openbmc_project.FruDevice.service"
SYSTEMD_SERVICE:devicetree-vpd = "devicetree-vpd-parser.service"
SYSTEMD_SERVICE:gpio-presence = "xyz.openbmc_project.gpiopresence.service"

inherit pkgconfig meson systemd python3native

EXTRA_OEMESON = "-Dtests=disabled"
EXTRA_ENTITY_MANAGER_PACKAGES = " \
    ${@bb.utils.contains('PACKAGECONFIG', 'dts-vpd', 'devicetree-vpd', '', d)} \
    ${@bb.utils.contains('PACKAGECONFIG', 'gpio-presence', 'gpio-presence', '', d)} \
    ${@bb.utils.contains('PACKAGECONFIG', 'ipmi-fru', 'fru-device', '', d)} \
    "

do_install:append() {
    # Downstream layers may provide block-list.json via file://.
    # Install whichever was fetched (flat or in override subdirs),
    # falling back to upstream meson default when none provided.
    if [ -e ${UNPACKDIR}/block-list.json ]; then
        install -m 0644 -D ${UNPACKDIR}/block-list.json ${D}${datadir}/${BPN}/block-list.json
    else
        for f in ${UNPACKDIR}/*/block-list.json; do
            [ -e "$f" ] || continue
            install -m 0644 -D "$f" ${D}${datadir}/${BPN}/block-list.json
            break
        done
    fi
}

FILES:${PN} += " \
    ${datadir}/dbus-1/system-services/xyz.openbmc_project.EntityManager.service \
    "
FILES:fru-device = "${bindir}/fru-device ${datadir}/${BPN}/block-list.json"
FILES:devicetree-vpd = "${bindir}/devicetree-vpd-parser"
FILES:gpio-presence = "${bindir}/gpio-presence-sensor"

RRECOMMENDS:${PN} = " \
    ${@bb.utils.contains('PACKAGECONFIG', 'dts-vpd', 'devicetree-vpd', '', d)} \
    ${@bb.utils.contains('PACKAGECONFIG', 'gpio-presence', 'gpio-presence', '', d)} \
    ${@bb.utils.contains('PACKAGECONFIG', 'ipmi-fru', 'fru-device', '', d)} \
    "

PACKAGE_BEFORE_PN = "${EXTRA_ENTITY_MANAGER_PACKAGES}"
