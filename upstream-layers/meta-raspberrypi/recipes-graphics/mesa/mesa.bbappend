FILESEXTRAPATHS:prepend:rpi := "${THISDIR}/${PN}:"

PACKAGECONFIG:append:rpi = " gallium vc4 v3d ${@bb.utils.contains('DISTRO_FEATURES', 'vulkan', 'vulkan broadcom', '', d)}"

# Upstream in 26.2.8 and 26.3.2.
SRC_URI:append:rpi = " \
    file://0001-broadcom-compiler-scalarize-every-phi.patch \
    file://0002-vc4-scalarize-every-phi.patch \
"
