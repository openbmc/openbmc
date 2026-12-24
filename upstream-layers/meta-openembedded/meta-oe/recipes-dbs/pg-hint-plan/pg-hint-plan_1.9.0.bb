SUMMARY = "Planner hints for PostgreSQL"
DESCRIPTION = "pg_hint_plan lets a query carry hints in a special SQL \
comment that tell the PostgreSQL planner which scan methods, join methods \
and join order to use. Hints can also be stored in a table and matched to \
queries by query ID."
HOMEPAGE = "https://github.com/ossc-db/pg_hint_plan"
BUGTRACKER = "https://github.com/ossc-db/pg_hint_plan/issues"
LICENSE = "BSD-3-Clause AND PostgreSQL"
LIC_FILES_CHKSUM = "file://COPYRIGHT;md5=54c687e5cf7a79aeee1e9e0d18c3bf2b \
                    file://COPYRIGHT.postgresql;md5=b961de42bc88612f4beb10259b1f8f00"

SRC_URI = "git://github.com/ossc-db/pg_hint_plan.git;protocol=https;branch=PG19;tag=REL19_${@d.getVar('PV').replace('.', '_')}"
SRCREV = "4d3e9164dc2dc1b10dfe0c5e7a3cfe7983a8688d"

UPSTREAM_CHECK_GITTAGREGEX = "REL19_(?P<pver>\d+(_\d+)+)"

inherit ptest-pgxs

DEPENDS += "flex-native"

PTEST_PGXS_CONF = "shared_preload_libraries = 'pg_hint_plan'"

RDEPENDS:${PN}-ptest += "hypopg postgresql-contrib"
