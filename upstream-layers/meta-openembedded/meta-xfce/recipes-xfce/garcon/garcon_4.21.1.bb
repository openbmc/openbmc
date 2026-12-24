DESCRIPTION = "Xfce Menu Library"
HOMEPAGE = "https://docs.xfce.org/xfce/garcon/start"
SECTION = "x11/libs"
LICENSE = "GFDL-1.1-no-invariants-only AND LGPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=04a01abcbdabffae1ca26335a293276b"
DEPENDS = "xfce4-dev-tools-native libxfce4ui"

XFCE_COMPRESS_TYPE = "xz"
XFCEBASEBUILDCLASS = "meson"

inherit xfce gtk-doc gobject-introspection features_check

GTKDOC_MESON_OPTION = "gtk-doc"

# xfce4 depends on libwnck3, gtk+3 and libepoxy need to be built with x11 PACKAGECONFIG.
# cairo would at least needed to be built with xlib.
ANY_OF_DISTRO_FEATURES = "${GTK3DISTROFEATURES}"

SRC_URI += "file://0001-xfce-applications.menu-don-t-bloat-settings-menu-by-.patch"
SRC_URI[sha256sum] = "3b392d32b2b8593e7c667787b97e22a4b8d4e365b3a35e70995c991a8aa7b1fe"

EXTRA_OEMESON = "-Dtests=false"

FILES:${PN} += "${datadir}/desktop-directories"
