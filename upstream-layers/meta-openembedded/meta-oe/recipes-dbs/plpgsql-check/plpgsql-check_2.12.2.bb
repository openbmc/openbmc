SUMMARY = "Extended checks for PL/pgSQL functions in PostgreSQL"
DESCRIPTION = "plpgsql_check is a PostgreSQL extension that checks PL/pgSQL \
functions for errors the PL/pgSQL compiler does not report, such as \
references to missing tables or columns and type mismatches in embedded \
SQL. It also provides a profiler and a tracer for PL/pgSQL code."
HOMEPAGE = "https://github.com/okbob/plpgsql_check"
BUGTRACKER = "https://github.com/okbob/plpgsql_check/issues"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=ea648cd65ba33a15b34c3b1ca0007916"

SRC_URI = "git://github.com/okbob/plpgsql_check.git;protocol=https;branch=master;tag=v${PV}"
SRCREV = "fe945c992c945635c12f31920771ff27fcc39cae"

inherit ptest-pgxs
