SUMMARY = "Xfce configuration daemon and utilities"
HOMEPAGE = "https://docs.xfce.org/xfce/xfconf/start"
SECTION = "x11/wm"
LICENSE = "GPL-2.0-or-later"
LIC_FILES_CHKSUM = "file://COPYING;md5=59530bdf33659b29e73d4adb9f9f6552"
DEPENDS = "libxfce4util perl intltool-native xfce4-dev-tools-native"

XFCE_COMPRESS_TYPE = "xz"
XFCEBASEBUILDCLASS = "meson"
GTKDOC_MESON_OPTION = "gtk-doc"

inherit xfce gtk-doc gobject-introspection bash-completion vala

SRC_URI[sha256sum] = "5c318b0d1057cbf686d4d921e4edd3b72c9443f5e86fd8d8f9ca9c25e50f9fcd"

FILES:${PN} += "${libdir}/xfce4/xfconf/xfconfd \
                ${libdir}/gio/modules/libxfconfgsettingsbackend.so \
                ${datadir}/dbus-1/services/org.xfce.Xfconf.service \
                ${systemd_user_unitdir}/xfconfd.service \
                "

PACKAGECONFIG[gsettings-backend] = "-Dgsettings-backend=true,-Dgsettings-backend=false,"

