FILESEXTRAPATHS:prepend:sbp1 := "${THISDIR}/${BPN}:"

SRC_URI:append:sbp1 = " \
    file://block-list.json \
    "

