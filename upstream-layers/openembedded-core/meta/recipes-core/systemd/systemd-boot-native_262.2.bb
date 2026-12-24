require systemd.inc
FILESEXTRAPATHS =. "${FILE_DIRNAME}/systemd:"

inherit native

deltask do_configure
deltask do_compile

do_install () {
       install -Dm 0755 ${S}/src/ukify/ukify.py ${D}${bindir}/ukify
       # hardware ID tables for "ukify --hwids", as installed by systemd
       install -d ${D}${nonarch_libdir}/systemd/boot
       cp -R --no-preserve=ownership ${S}/src/boot/hwids ${D}${nonarch_libdir}/systemd/boot/
       rm -rf ${D}${nonarch_libdir}/systemd/boot/hwids/test
}
addtask install after do_patch

PACKAGES = "${PN}"

FILES:${PN} = "${bindir}/ukify ${nonarch_libdir}/systemd/boot/hwids"

RDEPENDS:${PN} += "python3-pefile-native"
