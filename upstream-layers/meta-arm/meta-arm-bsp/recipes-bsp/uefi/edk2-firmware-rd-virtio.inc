# Include from RD EDK2 machine configurations to describe the FVP
# virtio-net and virtio RNG MMIO devices in ACPI for Linux enumeration.
FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

SRC_URI:append = " \
    file://0001-Platform-Sgi-describe-the-virtio-net-MMIO-window.patch;patchdir=edk2-platforms \
    file://0002-Platform-Sgi-describe-virtio-RNG-to-ACPI-systems.patch;patchdir=edk2-platforms \
"
