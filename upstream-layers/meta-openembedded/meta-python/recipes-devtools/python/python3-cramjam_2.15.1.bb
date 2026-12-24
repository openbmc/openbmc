SUMMARY = "Python bindings to compression algorithms in Rust"
DESCRIPTION = "cramjam provides thin Python bindings to the Rust \
implementations of snappy, lz4, bzip2, brotli, xz, zstd, gzip, zlib and \
deflate compression."
HOMEPAGE = "https://github.com/milesgranger/cramjam"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=a73b65c6322eb0466b467634152cb7be"

SRC_URI[sha256sum] = "24fb6788d6e4e1c087fe527dfe524eb06d32cd6f61e674183c5dba4f716aeecc"

require ${BPN}-crates.inc

inherit pypi python_maturin cargo-update-recipe-crates pkgconfig

# Keep the debug info (maturin and the cargo release profile both strip);
# OE strips the module itself
do_configure:prepend() {
    sed -i 's/^strip = true$/strip = false/' ${S}/pyproject.toml
}
export CARGO_PROFILE_RELEASE_STRIP = "false"

BBCLASSEXTEND = "native nativesdk"
