FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

SRC_URI:append = " file://block-list.json"

EXTRA_OEMESON:append = " \
    -Dfru-device-resizefru=true \
    -Dnew-device-detection=false \
"

