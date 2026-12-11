FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

# Systems with IBM processors tend to use IBM-formatted VPD, so fru-device
# shouldn't be enabled.
SYSTEMD_AUTO_ENABLE:fru-device:ibm-power-cpu = "disable"

SRC_URI:append:ibm-power-cpu = " file://block-list.json"

