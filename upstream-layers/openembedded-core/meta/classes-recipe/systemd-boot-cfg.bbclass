#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

require conf/image-uefi.conf

SYSTEMD_BOOT_CFG ?= "${S}/loader.conf"
SYSTEMD_BOOT_ENTRIES_DIR ?= "${S}/entries"
SYSTEMD_BOOT_ENTRIES ?= ""
SYSTEMD_BOOT_TIMEOUT ?= "10"

# Optional: write Type #1 entries that reference a UKI instead of a kernel.
# SYSTEMD_BOOT_UKI is the UKI's path on the ESP, e.g. "/EFI/Linux/${UKI_FILENAME}".
SYSTEMD_BOOT_UKI ?= ""
SYSTEMD_BOOT_UKI_TITLE ?= "${DISTRO_NAME}"
SYSTEMD_BOOT_UKI_VERSION ?= ""
SYSTEMD_BOOT_UKI_SORT_KEY ?= ""

# Uses MACHINE specific KERNEL_IMAGETYPE
PACKAGE_ARCH = "${MACHINE_ARCH}"

# Need UUID utility code.
inherit fs-uuid

python build_efi_cfg() {
    labels = d.getVar('LABELS')
    if not labels:
        bb.debug(1, "LABELS not defined, nothing to do")
        return

    if labels == []:
        bb.debug(1, "No labels, nothing to do")
        return

    cfile = d.getVar('SYSTEMD_BOOT_CFG')
    cdir = os.path.dirname(cfile)
    if not os.path.exists(cdir):
        os.makedirs(cdir)
    try:
         cfgfile = open(cfile, 'w')
    except OSError:
        bb.fatal('Unable to open %s' % cfile)

    cfgfile.write('# Automatically created by OE\n')
    cfgfile.write('default %s.conf\n' % (labels.split()[0]))
    timeout = d.getVar('SYSTEMD_BOOT_TIMEOUT')
    if timeout:
        cfgfile.write('timeout %s\n' % timeout)
    else:
        cfgfile.write('timeout 10\n')
    cfgfile.close()

    entries_dir = d.getVar('SYSTEMD_BOOT_ENTRIES_DIR')
    if not os.path.exists(entries_dir):
        os.makedirs(entries_dir)

    uki = d.getVar('SYSTEMD_BOOT_UKI')
    for label in labels.split():
        localdata = d.createCopy()

        entryfile = "%s/%s.conf" % (entries_dir, label)
        d.appendVar("SYSTEMD_BOOT_ENTRIES", " " + entryfile)
        try:
            entrycfg = open(entryfile, "w")
        except OSError:
            bb.fatal('Unable to open %s' % entryfile)

        if uki:
            entrycfg.write('title %s\n' % d.getVar('SYSTEMD_BOOT_UKI_TITLE'))
            sort_key = d.getVar('SYSTEMD_BOOT_UKI_SORT_KEY')
            if sort_key:
                entrycfg.write('sort-key %s\n' % sort_key)
            version = d.getVar('SYSTEMD_BOOT_UKI_VERSION')
            if version:
                entrycfg.write('version %s\n' % version)
            entrycfg.write('architecture %s\n' % d.getVar('EFI_ARCH'))
            entrycfg.write('uki %s\n' % uki)
            entrycfg.close()
            continue

        entrycfg.write('title %s\n' % label)

        kernel = localdata.getVar("KERNEL_IMAGETYPE")
        entrycfg.write('linux /%s\n' % kernel)

        append = localdata.getVar('APPEND')
        initrd = localdata.getVar('INITRD')

        if initrd:
            entrycfg.write('initrd /initrd\n')
        lb = label
        if label == "install":
            lb = "install-efi"
        entrycfg.write('options LABEL=%s ' % lb)
        if append:
            append = replace_rootfs_uuid(d, append)
            entrycfg.write('%s' % append)
        entrycfg.write('\n')
        entrycfg.close()
}
