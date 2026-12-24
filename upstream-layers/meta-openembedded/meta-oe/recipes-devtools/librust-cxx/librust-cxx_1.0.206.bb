SUMMARY = "Safe interoperability between Rust and C++"
HOMEPAGE = "https://crates.io/crates/cxx"
DESCRIPTION = "cxx is a library that enables safe and efficient interoperability \
               between Rust and C++ code. It defines the FFI boundary in a single \
               Rust module, allowing static analysis of types and function signatures \
               for compatibility and safety. The library generates the necessary Rust \
               and C++ bindings automatically during the build process. It provides near \
               zero-overhead integration and supports idiomatic use of common Rust and C++ \
               standard library types."

LICENSE = "MIT"
LIC_FILES_CHKSUM = " \
    file://LICENSE-MIT;md5=b377b220f43d747efdec40d69fcaa69d \
"

SRC_URI = "crate://crates.io/cxx/${PV};name=cxx"
SRC_URI[cxx.sha256sum] = "e19ec635c6449d7e7eb7cd21c5ffe4d500a5197e7c3458914313375e298712e7"

S = "${CARGO_VENDORING_DIRECTORY}/cxx-${PV}"

DEBUG_PREFIX_MAP += "-ffile-prefix-map=${CARGO_HOME}=${TARGET_DBGSRC_DIR}"

inherit cargo cargo-update-recipe-crates

require ${BPN}-crates.inc

do_install () {
    install -d ${D}${rustlibdir}
    install -m 0644 ${B}/target/${RUST_TARGET_SYS}/${BUILD_DIR}/build/*/*/out/*.rlib \
                    ${B}/target/${RUST_TARGET_SYS}/${BUILD_DIR}/build/*/*/out/*.rmeta \
                    ${D}${rustlibdir}
}

BBCLASSEXTEND = "native"
