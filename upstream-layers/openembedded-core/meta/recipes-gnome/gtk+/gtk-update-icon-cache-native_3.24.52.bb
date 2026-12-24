SUMMARY = "Tool to create GTK icon caches"
HOMEPAGE = "http://www.gtk.org"
DEPENDS = "gdk-pixbuf-native glib-2.0-native"

# This recipe is currently based on GTK+ 3 simply because that version of the
# gtk-icon-cache-update sources are slightly easier to build standalone. The end
# result is identical.

LICENSE = "LGPL-2.0-only AND LGPL-2.0-or-later AND LGPL-2.1-or-later"
LIC_FILES_CHKSUM = "file://COPYING;md5=5f30f0716dfdd0d91eb439ebec522ec2 \
                    file://gtk/gtk.h;endline=25;md5=1d8dc0fccdbfa26287a271dce88af737 \
                    file://gdk/gdk.h;endline=25;md5=c920ce39dc88c6f06d3e7c50e08086f2 \
                    file://tests/testgtk.c;endline=25;md5=cb732daee1d82af7a2bf953cf3cf26f1"

SRC_URI[archive.sha256sum] = "80931fa472a77b9a164f6740e3c0b444fac6770054632d35a7ff9d679e5e7b9f"

GNOMEBN = "gtk"
S = "${UNPACKDIR}/${GNOMEBN}-${PV}"

# We manually build a single file, so there's no need to inherit a build class
GNOMEBASEBUILDCLASS = ""

inherit gettext gnomebase native

do_configure() {
    :
}

do_compile() {
    touch ${S}/config.h
    ${BUILD_CC} \
        ${BUILD_CPPFLAGS} ${BUILD_CFLAGS} ${BUILD_LDFLAGS} \
        ${S}/gtk/updateiconcache.c -o ${WORKDIR}/gtk-update-icon-cache \
        -I${S} -DGETTEXT_PACKAGE=\"gtk30\" \
        $(pkg-config --cflags --libs glib-2.0 gdk-pixbuf-2.0)
}

do_install() {
    install -d ${D}${bindir}
    install ${WORKDIR}/gtk-update-icon-cache ${D}${bindir}/gtk-update-icon-cache
    create_wrapper ${D}/${bindir}/gtk-update-icon-cache \
                GDK_PIXBUF_MODULE_FILE=${STAGING_LIBDIR_NATIVE}/gdk-pixbuf-2.0/2.10.0/loaders.cache
   
}
