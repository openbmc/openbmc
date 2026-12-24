SUMMARY = "Sampling based statistics of wait events for PostgreSQL"
DESCRIPTION = "pg_wait_sampling collects the wait events of PostgreSQL \
processes with a background worker that samples them at a fixed rate, \
and shows the current events, a history and a per-process profile in \
views. It must be loaded with shared_preload_libraries."
HOMEPAGE = "https://github.com/postgrespro/pg_wait_sampling"
BUGTRACKER = "https://github.com/postgrespro/pg_wait_sampling/issues"
LICENSE = "PostgreSQL"
LIC_FILES_CHKSUM = "file://LICENSE;md5=4860e45b6d5cad8a7bce7d1118ade4dc"

SRC_URI = "git://github.com/postgrespro/pg_wait_sampling.git;protocol=https;branch=master;tag=v${PV}"
SRCREV = "7e3a5fc937393596c0a51c5881dd63d7208408d1"

inherit ptest-pgxs
