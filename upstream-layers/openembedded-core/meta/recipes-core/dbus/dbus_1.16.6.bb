SUMMARY = "D-Bus message bus"
DESCRIPTION = "D-Bus is a message bus system, a simple way for applications to talk to one another. In addition to interprocess communication, D-Bus helps coordinate process lifecycle; it makes it simple and reliable to code a \"single instance\" application or daemon, and to launch applications and daemons on demand when their services are needed."
HOMEPAGE = "https://dbus.freedesktop.org"
SECTION = "base"

inherit meson pkgconfig gettext upstream-version-is-even ptest-gnome

# D-Bus publishes bugfix/security-only micro releases on its stable
# (even-minor) branches. Odd-minor development branches (e.g. 1.17.x) are
# not supported at all and receive no bug fixes, not even for security
# vulnerabilities, so only the even-minor stable series is tracked here.
inherit upstream-stable-release-point

LICENSE = "AFL-2.1 OR GPL-2.0-or-later"
LIC_FILES_CHKSUM = "file://COPYING;md5=eb0ffc69a965797a3d6686baa153ef05 \
                    file://dbus/dbus.h;beginline=6;endline=22;md5=df4251a6c6e15e6a9e3c77b2ac30065d \
                    "

SRC_URI = "https://dbus.freedesktop.org/releases/dbus/dbus-${PV}.tar.xz \
           file://run-ptest \
           file://dbus-1.init \
           "

SRC_URI[sha256sum] = "b22886548ec21a2a8347b47f32f0b97ec911c4cac86c421dc1e9ac52ed4d354a"

EXTRA_OEMESON = "-Dxml_docs=disabled \
                 -Ddoxygen_docs=disabled \
                 -Dsystem_socket=/run/dbus/system_bus_socket \
                 -Dchecks=true \
                 -Druntime_dir=${runtimedir} \
                 -Dtest_socket_dir=/tmp \
                 -Dsession_socket_dir=/tmp \
                "

PACKAGECONFIG ??= "${@bb.utils.filter('DISTRO_FEATURES', 'audit systemd x11', d)} \
                   message-bus traditional-activation user-session \
                  ${@'tests' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''} \
                  "
PACKAGECONFIG:class-native = ""
PACKAGECONFIG:class-nativesdk = ""

PACKAGECONFIG[message-bus] = "-Dmessage_bus=true,-Dmessage_bus=false,expat"
PACKAGECONFIG[systemd] = "-Dsystemd=enabled -Dsystemd_system_unitdir=${systemd_system_unitdir},-Dsystemd=disabled,systemd"
PACKAGECONFIG[x11] = "-Dx11_autolaunch=enabled,-Dx11_autolaunch=disabled, virtual/libx11 libsm"
PACKAGECONFIG[traditional-activation] = "-Dtraditional_activation=true,-Dtraditional_activation=false"
PACKAGECONFIG[user-session] = "-Duser_session=true -Dsystemd_user_unitdir=${systemd_user_unitdir},-Duser_session=false"
PACKAGECONFIG[verbose-mode] = "-Dverbose_mode=true,-Dverbose_mode=false,,"
PACKAGECONFIG[audit] = "-Dlibaudit=enabled,-Dlibaudit=disabled,audit"
PACKAGECONFIG[selinux] = "-Dselinux=enabled,-Dselinux=disabled,libselinux"
PACKAGECONFIG[tests] = "-Dmodular_tests=enabled -Dinstalled_tests=true,-Dmodular_tests=disabled -Dinstalled_tests=false,glib-2.0"

DEPENDS = "virtual/libintl"
RDEPENDS:${PN} += "${@bb.utils.contains('PACKAGECONFIG', 'message-bus', '${PN}-daemon', '', d)} ${PN}-common ${PN}-tools"
RDEPENDS:${PN}:class-native = ""

inherit systemd useradd update-rc.d

INITSCRIPT_NAME = "dbus-1"
INITSCRIPT_PARAMS = "start 02 5 3 2 . stop 20 0 1 6 ."

PACKAGES =+ "${PN}-lib ${PN}-common ${PN}-daemon ${PN}-tools"

USERADD_PACKAGES = "dbus-common"
USERADD_PARAM:dbus-common = "--system --home ${localstatedir}/lib/dbus \
                             --no-create-home --shell /bin/false \
                             --user-group messagebus"

CONFFILES:${PN} = "${sysconfdir}/dbus-1/system.conf ${sysconfdir}/dbus-1/session.conf"

DEBIANNAME:${PN} = "dbus-1"

FILES:${PN} = "${bindir}/dbus-launch \
               ${libexecdir}/dbus* \
               ${sysconfdir} \
               ${localstatedir} \
               ${systemd_system_unitdir} \
               ${systemd_user_unitdir} \
               ${nonarch_libdir}/tmpfiles.d/dbus.conf \
"
FILES:${PN}-common = "${sysconfdir}/dbus-1 \
                      ${datadir}/dbus-1/services \
                      ${datadir}/dbus-1/system-services \
                      ${datadir}/dbus-1/session.d \
                      ${datadir}/dbus-1/session.conf \
                      ${datadir}/dbus-1/system.d \
                      ${datadir}/dbus-1/system.conf \
                      ${systemd_system_unitdir}/dbus.socket \
                      ${systemd_system_unitdir}/sockets.target.wants \
                      ${systemd_user_unitdir}/dbus.socket \
                      ${systemd_user_unitdir}/sockets.target.wants \
                      ${nonarch_libdir}/sysusers.d/dbus.conf \
"
# The message bus executable on its own, without the system bus units, so that
# it can be installed next to another system bus implementation (dbus-broker)
# for things like test suites which start private buses.
FILES:${PN}-daemon = "${bindir}/dbus-daemon* \
                      ${bindir}/dbus-cleanup-sockets \
                      ${bindir}/dbus-run-session \
"
RDEPENDS:${PN}-daemon = "${PN}-common"
FILES:${PN}-tools = "${bindir}/dbus-uuidgen \
                     ${bindir}/dbus-send \
                     ${bindir}/dbus-monitor \
                     ${bindir}/dbus-update-activation-environment \
"
FILES:${PN}-lib = "${libdir}/lib*.so.*"
RRECOMMENDS:${PN}-lib = "${PN}"
RRECOMMENDS:${PN}-lib:class-target = "${VIRTUAL-RUNTIME_dbus}"
FILES:${PN}-dev += "${libdir}/dbus-1.0/include ${bindir}/dbus-test-tool ${datadir}/xml/dbus-1"

# Not using += or append here is to avoid adding PN as dependency.
# The tests start their own buses with dbus-daemon and talk to them with
# dbus-send; they don't need the system bus (dbus), which would conflict with
# other system bus implementations such as dbus-broker.
# using hard = also threw away gnome-desktop-testing, which ptest-gnome.bbclass adds the same way
# needs adding explicitly as well
RDEPENDS:${PN}-ptest = "bash gnome-desktop-testing \
                        make ${@bb.utils.contains('PACKAGECONFIG', 'message-bus', '${PN}-daemon', '', d)} ${PN}-tools"

pkg_postinst:${PN}() {
	if [ -z "$D" ] && [ -e /etc/init.d/populate-volatile.sh ] ; then
		/etc/init.d/populate-volatile.sh update
	fi
}

# dbus uses find_program() to find systemctl, which results in a build path in the
# user dbus.socket
EXTRA_OEMESON:append:class-target = " --cross-file=${WORKDIR}/dbus.cross"

do_configure:prepend:class-target() {
    cat >${WORKDIR}/dbus.cross <<EOF
[binaries]
systemctl = '${bindir}/systemctl'
EOF
}

do_install:append() {
	if ${@bb.utils.contains('PACKAGECONFIG', 'message-bus', 'true', 'false', d)}; then
		if ${@bb.utils.contains('DISTRO_FEATURES', 'sysvinit', 'true', 'false', d)}; then
			install -d ${D}${sysconfdir}/init.d
			sed 's:@bindir@:${bindir}:' < ${UNPACKDIR}/dbus-1.init > ${S}/dbus-1.init.sh
			install -m 0755 ${S}/dbus-1.init.sh ${D}${sysconfdir}/init.d/dbus-1

			install -d ${D}${sysconfdir}/default/volatiles
			echo "d messagebus messagebus 0755 /run/dbus none" \
			    > ${D}${sysconfdir}/default/volatiles/99_dbus

			if ${@bb.utils.contains('PACKAGECONFIG', 'systemd', 'true', 'false', d)}; then
				# symlink dbus-1.service to /dev/null to "mask" the service, This ensures
				# that if systemd and sysv init systems are both enabled, systemd doesn't
				# start two system buses (one from init.d/dbus-1, one from dbus.service).
				ln -s /dev/null ${D}${systemd_system_unitdir}/dbus-1.service
			fi
		fi

		mkdir -p ${D}${localstatedir}/lib/dbus
		chown messagebus:messagebus ${D}${localstatedir}/lib/dbus
	else
		# This gets installed even if the bus is disabled
		rm -rf ${D}${localstatedir}
	fi

	if [ "${@bb.utils.contains('PACKAGECONFIG', 'traditional-activation', '1', '0', d)}" = "1" ]
	then
		chown root:messagebus ${D}${libexecdir}/dbus-daemon-launch-helper
		chmod 4755 ${D}${libexecdir}/dbus-daemon-launch-helper
	fi

	# Remove /run as it is created on startup
	rm -rf ${D}${runtimedir}
}

BBCLASSEXTEND = "native nativesdk"

CVE_PRODUCT += "d-bus_project:d-bus freedesktop:dbus freedesktop:libdbus"
