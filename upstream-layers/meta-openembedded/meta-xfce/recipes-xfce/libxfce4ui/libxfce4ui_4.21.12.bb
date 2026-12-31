SUMMARY = "Xfce4 Widget library and X Window System interaction"
HOMEPAGE = "https://docs.xfce.org/xfce/libxfce4ui/start"
SECTION = "x11/libs"
LICENSE = "LGPL-2.0-or-later"
LIC_FILES_CHKSUM = "file://COPYING;md5=4cf66a4984120007c9881cc871cf49db"
DEPENDS = "intltool-native perl-native glib-2.0-native gtk+3 libxfce4util xfce4-dev-tools xfconf gdk-pixbuf libxkbcommon"

XFCE_COMPRESS_TYPE = "xz"
XFCEBASEBUILDCLASS = "meson"

inherit xfce gtk-doc gobject-introspection features_check

# libxfce4ui uses 'gtk-doc' instead of 'docs' for meson option
GTKDOC_MESON_OPTION = "gtk-doc"

# xfce4 depends on libwnck3. gtk+3 and libepoxy need to be built with x11 PACKAGECONFIG.
# cairo would at least needed to be built with xlib.
ANY_OF_DISTRO_FEATURES = "${GTK3DISTROFEATURES}"
REQUIRED_DISTRO_FEATURES = "${@bb.utils.contains('DISTRO_FEATURES', 'x11','opengl', "", d)}"

# TODO: Check if 0001-... can go
SRC_URI += " file://0001-libxfce4kbd-private-xfce4-keyboard-shortcuts.xml-fix.patch"
SRC_URI[sha256sum] = "c9de8a33d336208f565225a67b19ce1d6bfa53acfd37bf3e054a6db402fb097c"

EXTRA_OEMESON = "-Dvala=disabled -Dvendor-info=${DISTRO}"

PACKAGECONFIG ??= "${@bb.utils.filter('DISTRO_FEATURES', 'wayland x11', d)}"
PACKAGECONFIG[x11] = "-Dsession-management=enabled,-Dsession-management=disabled,libepoxy libice libsm"
PACKAGECONFIG[wayland] = "-Dwayland=enabled,-Dwayland=disabled,wayland wayland-native wayland-protocols"
