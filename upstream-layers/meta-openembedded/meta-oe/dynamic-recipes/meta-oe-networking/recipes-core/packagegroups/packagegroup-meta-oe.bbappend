RDEPENDS:packagegroup-meta-oe-support:append:x86 = "${@bb.utils.have_layer('meta-oe-filesystems', d, ' open-vm-tools', '')}"
RDEPENDS:packagegroup-meta-oe-support:append:x86-64 = "${@bb.utils.have_layer('meta-oe-filesystems', d, ' open-vm-tools', '')}"
