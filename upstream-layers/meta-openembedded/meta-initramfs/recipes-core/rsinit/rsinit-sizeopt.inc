# Size optimized build configuration, shared by rsinit-small and rsinit-tiny.
# Uses nightly features via RUSTC_BOOTSTRAP and the [minimal] profile of
# Cargo.toml.

# NOTE:
# Fully static linked build requires musl as of now because
# crt-static-respected is not set for glibc. The fully static link option was
# added to OE-core by commit: 75409c60e9e6 ("rust: enable fully static linking
# with TCLIBC=musl").
RUSTFLAGS:append = " \
    -C target-feature=+crt-static \
    -Z location-detail=none \
    -Z unstable-options \
    -C panic=immediate-abort \
    -Z panic_abort_tests \
    -Z fmt-debug=none \
"

# Rebuild the Rust standard library with the size optimized profile and std
# features using cargo's unstable -Z build-std. The std sources are taken from
# the rust-src copy staged by rust-native, the crates.io dependencies of std
# from its vendor directory.
CARGO_BUILD_FLAGS:append = " \
    -Z build-std=std,panic_abort \
    -Z build-std-features=optimize_for_size \
"
RUST_PANIC_STRATEGY = "abort"

# Allow -Z options with the stable toolchain. Exported instead of being set in
# do_compile as other tasks (e.g. do_compile_ptest_cargo) run cargo with
# CARGO_BUILD_FLAGS as well.
export RUSTC_BOOTSTRAP = "1"

RSINIT_STD_VENDOR_DIR = "${STAGING_LIBDIR_NATIVE}/rustlib/src/rust/library/vendor"

# cargo resolves the crates.io dependencies of std through the same source
# replacement as those of the recipe, so add them to the vendoring directory.
# Crates already provided by SRC_URI are kept. Links from a previous run are
# removed first, as the vendored crates change with the toolchain.
rsinit_link_std_vendor() {
    if [ ! -d "${RSINIT_STD_VENDOR_DIR}" ]; then
        bbfatal "${RSINIT_STD_VENDOR_DIR} not found"
    fi

    find "${CARGO_VENDORING_DIRECTORY}" -maxdepth 1 -lname "${RSINIT_STD_VENDOR_DIR}/*" -delete
    for c in "${RSINIT_STD_VENDOR_DIR}"/*; do
        dst="${CARGO_VENDORING_DIRECTORY}/$(basename "$c")"
        [ -e "$dst" ] || ln -s "$c" "$dst"
    done
}

do_configure[postfuncs] += "rsinit_link_std_vendor"

CARGO_PROFILE = "minimal"

# A fully static binary has no dynamic section, so the usual link QA does not
# apply. The libc-musl override can be removed once glibc supports fully static
# linking as well.
INSANE_SKIP:${PN}:append:libc-musl = " ldflags textrel"
INSANE_SKIP:${PN}-ptest:append:libc-musl = " ldflags textrel"
