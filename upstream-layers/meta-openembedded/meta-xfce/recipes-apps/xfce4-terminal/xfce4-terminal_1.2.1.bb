SUMMARY = "Terminal emulator for the Xfce desktop environment"
HOMEPAGE = "https://docs.xfce.org/apps/xfce4-terminal/start"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=b234ee4d69f5fce4486a80fdaf4a4263"
DEPENDS = "glib-2.0 gtk+3 vte libxfce4ui libxslt-native docbook-xsl-stylesheets-native gtk-doc-native"

XFCE_COMPRESS_TYPE = "xz"
XFCEBASEBUILDCLASS = "meson"

inherit xfce-app

SRC_URI[sha256sum] = "6bf71b63bab1b0c65171b28efce56934510323f46a1f1a806d1feebd1f2a6ece"

FILES:${PN} += " \
    ${datadir}/xfce4 \
    ${datadir}/gnome-control-center \
"

RRECOMMENDS:${PN} += "vte-prompt"
