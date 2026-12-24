SUMMARY = "Unit testing framework for PostgreSQL"
DESCRIPTION = "pgTAP is a unit testing framework for PostgreSQL written in \
PL/pgSQL. It provides TAP emitting assertion functions for testing database \
schemas and the data in them."
HOMEPAGE = "https://pgtap.org/"
BUGTRACKER = "https://github.com/theory/pgtap/issues"
LICENSE = "PostgreSQL"
LIC_FILES_CHKSUM = "file://README.md;beginline=134;endline=153;md5=e4d1f11c1afbf62c6115b9614f954683"

SRC_URI = "git://github.com/theory/pgtap.git;protocol=https;branch=main;tag=v${PV}"
SRCREV = "968eb53a33114e83042b3bdb0c664b5b80cf8bdf"

inherit pgxs
