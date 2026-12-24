FILESEXTRAPATHS:prepend := "${THISDIR}/linux:"

require ${@bb.utils.contains_any('DISTRO_FEATURES', 'ima', 'linux_ima.inc', '', d)}
