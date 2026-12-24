include gsl.inc

SRC_URI = "${GNU_MIRROR}/gsl/gsl-${PV}.tar.gz"
SRC_URI[sha256sum] = "9af74cd9f2dde82f36eb9bab12b6c56e408f2f635f56e0b117cb29ba6dd1b31e"

# GNU_MIRROR resolves to ftpmirror.gnu.org, which round-robins to mirrors whose
# directory listings are not always parseable; check the canonical archive.
UPSTREAM_CHECK_URI = "https://ftp.gnu.org/gnu/gsl/"
UPSTREAM_CHECK_REGEX = "gsl-(?P<pver>\d+(\.\d+)+)\.tar\.gz"
