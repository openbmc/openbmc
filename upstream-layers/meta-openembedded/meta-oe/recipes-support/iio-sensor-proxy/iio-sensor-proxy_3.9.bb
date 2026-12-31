SUMMARY = "IIO sensors to D-Bus proxy"
DESCRIPTION = "iio-sensor-proxy exports accelerometers, ambient light sensors, \
compasses and proximity sensors over D-Bus. Desktop components use it for \
automatic screen rotation, automatic backlight brightness and compass heading."
HOMEPAGE = "https://gitlab.freedesktop.org/hadess/iio-sensor-proxy"
BUGTRACKER = "https://gitlab.freedesktop.org/hadess/iio-sensor-proxy/-/issues"
SECTION = "base"
LICENSE = "GPL-3.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=d32239bcb673463ab874e80d47fae504"

DEPENDS = "glib-2.0 glib-2.0-native libgudev polkit"

SRC_URI = "git://gitlab.freedesktop.org/hadess/iio-sensor-proxy.git;protocol=https;branch=master;tag=${PV}"
SRCREV = "0085ddf8ecb173a1c5fcf2344aa40e561125354f"

inherit meson pkgconfig features_check

REQUIRED_DISTRO_FEATURES = "systemd polkit"

PACKAGECONFIG ??= ""
PACKAGECONFIG[ssc] = "-Dssc-support=enabled,-Dssc-support=disabled,libssc"

EXTRA_OEMESON = " \
    -Dudevrulesdir=${nonarch_base_libdir}/udev/rules.d \
    -Dsystemdsystemunitdir=${systemd_system_unitdir} \
"

FILES:${PN} += " \
    ${datadir}/dbus-1/system.d \
    ${datadir}/polkit-1/actions \
    ${nonarch_base_libdir}/udev/rules.d \
    ${systemd_system_unitdir} \
"
