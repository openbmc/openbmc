# Size optimized build against the active TCLIBC. Linked statically if TCLIBC
# is musl, else dynamically due to missing toolchain support. See rsinit-tiny
# for a static build with glibc as TCLIBC.
#
# The ptests are built with the size optimized settings as well, so they also
# cover rsinit-tiny if TCLIBC is musl.

require rsinit.inc
require rsinit-sizeopt.inc

inherit ptest-cargo
