SUMMARY = "Error Test case that fails on do_compile"
DESCRIPTION = "This generates a compile time error to be used to for testing."
LICENSE = "MIT"

INHIBIT_DEFAULT_DEPS = True
EXCLUDE_FROM_WORLD = True

do_compile() {
        bbfatal "Failing as expected.";
}
