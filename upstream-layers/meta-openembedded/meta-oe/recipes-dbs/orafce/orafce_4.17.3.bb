SUMMARY = "Oracle compatibility functions and packages for PostgreSQL"
DESCRIPTION = "Orafce emulates a subset of the functions and packages of \
the Oracle RDBMS, to help port Oracle applications to PostgreSQL."
HOMEPAGE = "https://github.com/orafce/orafce"
BUGTRACKER = "https://github.com/orafce/orafce/issues"
LICENSE = "0BSD"
LIC_FILES_CHKSUM = "file://LICENSE;md5=09c24e9e5dd91a85f42ad51e37935780"

SRC_URI = "git://github.com/orafce/orafce.git;protocol=https;branch=master;tag=VERSION_${@d.getVar('PV').replace('.', '_')}"
SRCREV = "c03eefe5fcfe59c4a5b564676be3ffb33e191e5d"

UPSTREAM_CHECK_GITTAGREGEX = "VERSION_(?P<pver>\d+(_\d+)+)"

inherit pgxs

DEPENDS += "bison-native flex-native"
