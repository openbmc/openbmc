SUMMARY = "Incremental view maintenance for PostgreSQL"
DESCRIPTION = "pg_ivm adds incrementally maintainable materialized views \
(IMMVs) to PostgreSQL. An IMMV is kept up to date by triggers on its base \
tables, applying only the changes, so it needs no full refresh."
HOMEPAGE = "https://github.com/sraoss/pg_ivm"
BUGTRACKER = "https://github.com/sraoss/pg_ivm/issues"
LICENSE = "PostgreSQL"
LIC_FILES_CHKSUM = "file://LICENSE;md5=9802afb4f01687471056ec21eb8299c1"

SRC_URI = "git://github.com/sraoss/pg_ivm.git;protocol=https;branch=main;tag=v${PV}"
SRCREV = "678c37861080aa221b859cefaca98725646dbf7c"

inherit ptest-pgxs

RDEPENDS:${PN} += "postgresql-client"
