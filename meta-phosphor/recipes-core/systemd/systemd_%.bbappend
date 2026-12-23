FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"
PACKAGECONFIG = "\
        coredump \
        hostnamed \
        networkd \
        nss \
        pam \
        pstore \
        randomseed \
        resolved \
        seccomp \
        sysusers \
        timedated \
        timesyncd \
        zstd \
        "

# systemd-repart is pulled in by meta-tpm on tpm2 distros, but we ship no
# repart.d definitions; drop it (the refreshed systemd also requires
# fdisk alongside it, which we do not enable).
PACKAGECONFIG:remove = "repart"

EXTRA_OEMESON:append = " -Ddns-servers=''"

PACKAGES =+ "${PN}-catalog-extralocales"

RRECOMMENDS:${PN}:append:openbmc-phosphor = " phosphor-systemd-policy"

FILES:${PN}-catalog-extralocales = "\
    ${exec_prefix}/lib/systemd/catalog/*.*.catalog \
"

SRC_URI:append = " \
  file://40-hardware-watchdog.conf \
  file://10-run-always.conf \
  "

FILES:${PN}:append = " \
  ${systemd_unitdir}/system.conf.d/40-hardware-watchdog.conf \
  ${systemd_system_unitdir}/systemd-sysusers.service.d/10-run-always.conf \
  "

do_install:append() {
    install -d -m 0755 ${D}${systemd_unitdir}/system.conf.d/
    install -m 0644 ${UNPACKDIR}/40-hardware-watchdog.conf ${D}${systemd_unitdir}/system.conf.d/

    # systemd-sysusers is gated on ConditionNeedsUpdate=/etc, which compares
    # against the mtime of /usr. Reproducible builds pin that mtime, so once
    # /etc/.updated exists in a persistent /etc the condition is never met
    # again and sysusers.d fragments shipped by later updates never run.
    # Clear the unit's trigger conditions; sysusers is idempotent.
    install -d -m 0755 ${D}${systemd_system_unitdir}/systemd-sysusers.service.d/
    install -m 0644 ${UNPACKDIR}/10-run-always.conf ${D}${systemd_system_unitdir}/systemd-sysusers.service.d/

    # A number of udev devices would unlikely be present on a BMC and have large
    # helper executables associated with them.  Delete both the helpers and the
    # rules.
    for f in ata_id cdrom_id dmi_memory_id fido_id iocost v4l_id; do
        rm ${D}${libdir}/udev/${f}
    done
    for f in 60-cdrom_id.rules 70-memory.rules 60-fido-id.rules 90-iocost.rules 60-persistent-v4l.rules; do
        rm ${D}${libdir}/udev/rules.d/${f}
    done

    # ata_id has no rules file on its own
    sed -i '/IMPORT{program}="ata_id /d' ${D}${libdir}/udev/rules.d/60-persistent-storage.rules

    # No BMC boots via EFI/systemd-boot (all use u-boot), so the EFI boot
    # manager tool and the laptop hardware-ID database it carries are dead
    # weight. Delete both.
    rm -f ${D}${bindir}/bootctl
    rm -rf ${D}${nonarch_libdir}/systemd/boot/hwids
}

# udev is added to the USERADD_PACKAGES due to some 'render' group
# being necessary to create for /dev/dri handling, which we don't
# have to worry about.  A side-effect of this is udev would RDEPEND on
# 'shadow' which prevents us from putting it into the initramfs.  We
# have plenty of other stuff that RDEPENDS on 'shadow' so, remove udev
# from USERADD_PACKAGES to get around that.
USERADD_PACKAGES:remove = "udev"

ALTERNATIVE_LINK_NAME[init] = "${base_sbindir}/init"
ALTERNATIVE_PRIORITY[init] ?= "300"

ALTERNATIVE:${PN} += "init"
ALTERNATIVE_TARGET[init] = "${nonarch_libdir}/systemd/systemd"
