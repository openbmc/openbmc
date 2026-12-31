SUMMARY = "Oracle compatibility functions and packages for PostgreSQL"
DESCRIPTION = "Orafce emulates a subset of the functions and packages of \
the Oracle RDBMS, to help port Oracle applications to PostgreSQL."
HOMEPAGE = "https://github.com/orafce/orafce"
BUGTRACKER = "https://github.com/orafce/orafce/issues"
LICENSE = "0BSD"
LIC_FILES_CHKSUM = "file://LICENSE;md5=09c24e9e5dd91a85f42ad51e37935780"

SRC_URI = "git://github.com/orafce/orafce.git;protocol=https;branch=master;tag=VERSION_${@d.getVar('PV').replace('.', '_')}"
SRCREV = "273288a02a6996882ff1b32b325241e9c85fc861"

UPSTREAM_CHECK_GITTAGREGEX = "VERSION_(?P<pver>\d+(_\d+)+)"

inherit pgxs

DEPENDS += "bison-native flex-native"
