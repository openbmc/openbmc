SUMMARY = "Hypothetical indexes for PostgreSQL"
DESCRIPTION = "HypoPG adds hypothetical indexes to PostgreSQL. A \
hypothetical index costs no CPU or disk to create, and EXPLAIN shows \
whether the planner would use it for a query."
HOMEPAGE = "https://github.com/HypoPG/hypopg"
BUGTRACKER = "https://github.com/HypoPG/hypopg/issues"
LICENSE = "PostgreSQL"
LIC_FILES_CHKSUM = "file://LICENSE;md5=fd5e330374c6705d84fcf650c9daaa1b"

SRC_URI = "git://github.com/HypoPG/hypopg.git;protocol=https;branch=REL1_STABLE;tag=${PV}"
SRCREV = "32e0f751ef2bda3fa94ad1385604bf50b968d6f0"

inherit ptest-pgxs
