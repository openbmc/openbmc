SUMMARY = "With this program/Python library you can easily create mock objects on D-Bus"
HOMEPAGE = "https://pypi.org/project/python-dbusmock/"

LICENSE = "GPL-3.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=e6a600fd5e1d9cbde2d983680233ad02"

SRC_URI[sha256sum] = "f98644bd0fab8cc542156fdc45b7f72f6c32cd59df2df6ef7c2ea5cf503b400e"

PYPI_PACKAGE = "python-dbusmock"

inherit pypi python_setuptools_build_meta gobject-introspection-data
DEPENDS += "python3-setuptools-scm-native"

CVE_PRODUCT = "python-dbusmock_project:python-dbusmock"

RDEPENDS:${PN} += "\
    python3-dbus \
    python3-unittest \
    python3-xml \
    "

RRECOMMENDS:${PN} = "${@'${MLPREFIX}python3-pygobject' if d.getBool('GI_DATA_ENABLED') else ''}"

BBCLASSEXTEND = "native"
