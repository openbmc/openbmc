SUMMARY = "GNOME Console"
LICENSE = "GPL-3.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=8f0e2cd40e05189ec81232da84bd6e1a"

GTKIC_VERSION = "4"
inherit gnomebase gsettings gtk-icon-cache
REQUIRED_DISTRO_FEATURES = "opengl"

DEPENDS += " \
    glib-2.0 \
    gsettings-desktop-schemas \
    libadwaita \
    libgtop \
    pcre2 \
    vte \
"

SRC_URI[archive.sha256sum] = "f40d13903b1f067f0c02e0812f78df8ec25d8cd129794e7e46bd56ca0c156f2f"

EXTRA_OEMESON = "-Dtests=false"

FILES:${PN} += "${datadir}"
