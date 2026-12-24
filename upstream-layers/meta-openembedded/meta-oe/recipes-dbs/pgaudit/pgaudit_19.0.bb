SUMMARY = "Audit logging for PostgreSQL"
DESCRIPTION = "pgAudit provides detailed session and object audit logging \
through the standard PostgreSQL logging facility."
HOMEPAGE = "https://www.pgaudit.org/"
BUGTRACKER = "https://github.com/pgaudit/pgaudit/issues"
LICENSE = "PostgreSQL"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3350db487301f9819871fa9381027847"

# pgAudit is tied to the current PostgreSQL major version in the layer
SRC_URI = "git://github.com/pgaudit/pgaudit.git;protocol=https;branch=REL_19_STABLE;tag=${PV}"
SRCREV = "ee057ae20ec67997746aa10771d696c6406d7270"

UPSTREAM_CHECK_GITTAGREGEX = "(?P<pver>19(\.\d+)+)"

inherit pgxs
