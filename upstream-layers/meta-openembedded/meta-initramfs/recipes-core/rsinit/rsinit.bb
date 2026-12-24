# Default build: no size optimizations, linked dynamically against the active
# TCLIBC. See rsinit-small and rsinit-tiny for size optimized variants.

require rsinit.inc

inherit cargo-update-recipe-crates ptest-cargo
