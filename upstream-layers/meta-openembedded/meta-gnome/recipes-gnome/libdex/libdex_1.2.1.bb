LICENSE = "LGPL-2.1-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=4fbd65380cdd255951079008b364516c"

GNOMEBASEBUILDCLASS = "meson"
inherit features_check gnomebase upstream-version-is-even gobject-introspection

DEPENDS += " \
    glib-2.0 \
"
DEPENDS:append:libc-musl = " libucontext"

LDFLAGS:append:libc-musl = " -lucontext"

SRC_URI[archive.sha256sum] = "04097471d43fa726de39174f550a4a05470c5b063403a84a6fb43238986cba6f"

PACKAGECONFIG ?= ""
PACKAGECONFIG[pygobject] = "-Dpygobject=true,-Dpygobject=false,,python3-pygobject"

EXTRA_OEMESON += "-Dintrospection=enabled -Dvapi=false"

FILES:${PN} += "${libdir}/python3*/site-packages/gi/overrides"

REQUIRED_DISTRO_FEATURES = "gobject-introspection-data"
