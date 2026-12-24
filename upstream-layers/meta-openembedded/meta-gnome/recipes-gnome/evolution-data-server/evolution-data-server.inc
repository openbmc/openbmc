SUMMARY = "Evolution database backend server"
HOMEPAGE = "http://www.gnome.org/projects/evolution/"
BUGTRACKER = "https://bugzilla.gnome.org/"

LICENSE = "LGPL-2.0-only AND LGPL-2.0-or-later"
LIC_FILES_CHKSUM = "file://COPYING;md5=6a6e689d19255cf0557f3fe7d7068212 \
                    file://src/camel/camel.h;endline=5;md5=fd00ddcc6fd84a9e7c8a3b1f760617da \
                    file://src/libedataserver/e-data-server-util.h;endline=7;md5=48ebc221795bd4ff17dec7035065e865 \
                    "

GNOMEBASEBUILDCLASS = "cmake"
inherit gnomebase upstream-version-is-even

SRC_URI[archive.sha256sum] = "7872fc206b682e8fd8899bb251ad8790704f7b84f3bade48700051333573253d"
PV = "3.62.2"
