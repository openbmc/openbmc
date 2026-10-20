FILESEXTRAPATHS:prepend := "${THISDIR}/${PN}:"

SRC_URI:append = " \
    file://anacapa-temporary-software-versions.yml \
"

SETTINGS_BMC_TEMPLATES:append = " \
    anacapa-temporary-software-versions.yml \
"
