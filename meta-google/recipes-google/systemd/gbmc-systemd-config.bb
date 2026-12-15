SUMMARY = "Configures systemd settings for gBMC"
PR = "r1"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://${COREBASE}/meta/files/common-licenses/Apache-2.0;md5=89aea4e17d99a7cacdbeed46a0096b10"

inherit systemd

S = "${UNPACKDIR}"

SRC_URI:append = " \
  file://firmware-updates.target \
  file://firmware-updates-pre.target \
  file://gbmc-psu-hardreset-pre.target \
  file://gbmc-psu-hardreset-time.service \
  file://gbmc-psu-hardreset.target \
  file://hwclock-save.service \
  file://gbmc-enqueue-powercycle.sh \
  file://40-gbmc-forward.conf \
  file://40-gbmc-sysctl.conf \
  file://40-gbmc-time.conf \
  file://40-gbmc-networkd.conf \
  file://-bmc-gbmc-unused.network \
  file://10-gbmc.conf \
  file://10-reboot-timeout.conf \
  file://10-poweroff-timeout.conf \
  file://10-halt-timeout.conf \
  file://10-kexec-timeout.conf \
  file://delayed-reboot.service \
  file://76-gbmc-usb-net.rules \
  "

FILES:${PN}:append = " \
  ${nonarch_base_libdir}/udev/rules.d/76-gbmc-usb-net.rules \
  ${systemd_unitdir}/coredump.conf.d/40-gbmc-coredump.conf \
  ${systemd_unitdir}/resolved.conf.d/40-gbmc-nomdns.conf \
  ${systemd_unitdir}/timesyncd.conf.d/40-gbmc-time.conf \
  ${systemd_unitdir}/networkd.conf.d/40-gbmc-networkd.conf \
  ${systemd_unitdir}/network/-bmc-gbmc-unused.network \
  ${libdir}/sysctl.d/40-gbmc-sysctl.conf \
  ${libdir}/sysctl.d/40-gbmc-forward.conf \
  ${systemd_system_unitdir}/sysinit.target.wants/systemd-time-wait-sync.service \
  ${systemd_system_unitdir}/systemd-time-wait-sync.service.d/10-gbmc.conf \
  ${systemd_system_unitdir}/reboot.target.d/10-reboot-timeout.conf \
  ${systemd_system_unitdir}/poweroff.target.d/10-poweroff-timeout.conf \
  ${systemd_system_unitdir}/halt.target.d/10-halt-timeout.conf \
  ${systemd_system_unitdir}/kexec.target.d/10-kexec-timeout.conf \
  ${systemd_system_unitdir}/delayed-reboot.service \
  "

FILES:${PN}:append:dev = " \
  ${libdir}/sysctl.d/40-gbmc-debug.conf \
  "

SYSTEMD_SERVICE:${PN}:append = " \
  firmware-updates.target \
  firmware-updates-pre.target \
  gbmc-psu-hardreset-pre.target \
  gbmc-psu-hardreset-time.service \
  gbmc-psu-hardreset.target \
  hwclock-save.service \
  "

RDEPENDS:${PN}:append = " bash"
# Put coredumps in the journal to ensure they stay in ram
do_install() {
  install -d -m 0755 ${D}${systemd_unitdir}/coredump.conf.d
  printf "[Coredump]\nStorage=journal\n" \
    >${D}${systemd_unitdir}/coredump.conf.d/40-gbmc-coredump.conf

  install -d -m 0755 ${D}${systemd_unitdir}/resolved.conf.d
  printf "[Resolve]\nLLMNR=no\nMulticastDNS=resolve\n" \
    >${D}${systemd_unitdir}/resolved.conf.d/40-gbmc-nomdns.conf

  install -d -m 0755 ${D}${systemd_system_unitdir}
  install -m 0644 ${UNPACKDIR}/firmware-updates.target ${D}${systemd_system_unitdir}/
  install -m 0644 ${UNPACKDIR}/firmware-updates-pre.target ${D}${systemd_system_unitdir}/
  install -m 0644 ${UNPACKDIR}/gbmc-psu-hardreset-pre.target ${D}${systemd_system_unitdir}/
  install -m 0644 ${UNPACKDIR}/gbmc-psu-hardreset-time.service ${D}${systemd_system_unitdir}/
  install -m 0644 ${UNPACKDIR}/gbmc-psu-hardreset.target ${D}${systemd_system_unitdir}/
  install -m 0644 ${UNPACKDIR}/hwclock-save.service ${D}${systemd_system_unitdir}/
  # mask systemd-pstore.service to avoid copying logs to SPI
  mkdir -p ${D}${sysconfdir}/systemd/system
  ln -sv /dev/null ${D}${sysconfdir}/systemd/system/systemd-pstore.service
  # mask systemd kdump service since it is not used
  ln -sv /dev/null ${D}${sysconfdir}/systemd/system/kdump.service
  # mask systemd-nsresourced since it is not used
  ln -sv /dev/null ${D}${sysconfdir}/systemd/system/systemd-nsresourced.service
  # mask systemd-mountfsd.service since it is not used
  ln -sv /dev/null ${D}${sysconfdir}/systemd/system/systemd-mountfsd.service
  # mask systemd-sysext.service since it is not used
  ln -sv /dev/null ${D}${sysconfdir}/systemd/system/systemd-sysext.service
  # mask systemd-confext.service since it is not used
  ln -sv /dev/null ${D}${sysconfdir}/systemd/system/systemd-confext.service
  # mask networkd-wait-online.service to avoid waiting
  ln -sv /dev/null ${D}/${sysconfdir}/systemd/system/systemd-networkd-wait-online.service

  install -d -m0755 ${D}${bindir}
  install -D -m0755 ${UNPACKDIR}/gbmc-enqueue-powercycle.sh ${D}${bindir}/

  install -d -m0755 ${D}${libdir}/sysctl.d
  install -m 0644 ${UNPACKDIR}/40-gbmc-forward.conf ${D}${libdir}/sysctl.d/
  install -m 0644 ${UNPACKDIR}/40-gbmc-sysctl.conf ${D}${libdir}/sysctl.d/

  install -d -m 0755 ${D}${systemd_unitdir}/timesyncd.conf.d/
  install -D -m0644 ${UNPACKDIR}/40-gbmc-time.conf ${D}${systemd_unitdir}/timesyncd.conf.d/

  install -d -m 0755 ${D}${systemd_unitdir}/networkd.conf.d/
  install -D -m0644 ${UNPACKDIR}/40-gbmc-networkd.conf ${D}${systemd_unitdir}/networkd.conf.d/

  install -d -m 0755 ${D}${systemd_unitdir}/network/
  install -D -m0644 ${UNPACKDIR}/-bmc-gbmc-unused.network ${D}${systemd_unitdir}/network/

  mkdir -p ${D}${systemd_system_unitdir}/sysinit.target.wants/
  ln -sv ${systemd_system_unitdir}/systemd-time-wait-sync.service ${D}${systemd_system_unitdir}/sysinit.target.wants/
  mkdir -p ${D}${systemd_system_unitdir}/systemd-time-wait-sync.service.d/
  install -D -m0644 ${UNPACKDIR}/10-gbmc.conf ${D}${systemd_system_unitdir}/systemd-time-wait-sync.service.d/

  install -d -m 0755 ${D}${systemd_system_unitdir}/reboot.target.d/
  install -D -m0644 ${UNPACKDIR}/10-reboot-timeout.conf ${D}${systemd_system_unitdir}/reboot.target.d/

  install -d -m 0755 ${D}${systemd_system_unitdir}/poweroff.target.d/
  install -D -m0644 ${UNPACKDIR}/10-poweroff-timeout.conf ${D}${systemd_system_unitdir}/poweroff.target.d/

  install -d -m 0755 ${D}${systemd_system_unitdir}/halt.target.d/
  install -D -m0644 ${UNPACKDIR}/10-halt-timeout.conf ${D}${systemd_system_unitdir}/halt.target.d/

  install -d -m 0755 ${D}${systemd_system_unitdir}/kexec.target.d/
  install -D -m0644 ${UNPACKDIR}/10-kexec-timeout.conf ${D}${systemd_system_unitdir}/kexec.target.d/

  # Install new delayed-reboot.service
  install -m 0644 ${UNPACKDIR}/delayed-reboot.service ${D}${systemd_system_unitdir}/delayed-reboot.service

  install -d -m 0755 ${D}${nonarch_base_libdir}/udev/rules.d/
  install -D -m0644 ${UNPACKDIR}/76-gbmc-usb-net.rules ${D}${nonarch_base_libdir}/udev/rules.d/
}

do_install:append:dev() {
  printf "kernel.sysrq = 1\n" \
      >${D}${libdir}/sysctl.d/40-gbmc-debug.conf
}
