SUMMARY = "A graphical front-end for gcov"
DESCRIPTION = "LCOV is a graphical front-end for GCC's coverage testing \
tool gcov. It collects gcov data for multiple source files and creates \
HTML pages containing the source code annotated with coverage information. \
It also adds overview pages for easy navigation within the file structure. \
LCOV supports statement, function and branch coverage measurement."
HOMEPAGE = "https://github.com/linux-test-project/lcov"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=751419260aa954499f7abaabaa882bbe"

SRC_URI = "https://github.com/linux-test-project/lcov/releases/download/v${PV}/lcov-${PV}.tar.gz \
           file://0001-docs-Do-not-run-sphinx-build-goals-in-parallel.patch \
           "
SRC_URI[sha256sum] = "67a45db99b8ef0260c3fac9a2e3749fd8fa350a15e235dd3c29b356d97755c75"

UPSTREAM_CHECK_URI = "https://github.com/linux-test-project/lcov/releases"
UPSTREAM_CHECK_REGEX = "releases/tag/v(?P<pver>\d+(\.\d+)+)$"

PACKAGECONFIG ??= ""
PACKAGECONFIG[doc] = ",LCOV_NO_DOC=1,python3-sphinx-native python3-sphinx-rtd-theme-native"

EXTRA_OEMAKE += "${PACKAGECONFIG_CONFARGS}"

do_install() {
    # Pass the runtime PREFIX and the staging DESTDIR separately. lcov's
    # Makefile bakes the runtime --bindir/--libdir ($(PREFIX)/...) into the
    # installed perl modules and manpages, so folding ${D} into PREFIX would
    # embed the build path and trip the buildpaths QA check.
    oe_runmake install PREFIX=${prefix} DESTDIR=${D} CFG_DIR=${sysconfdir} LCOV_PERL_PATH="/usr/bin/env perl" LCOV_NO_XS=1

    # The upstream test suite is shipped under ${datadir}/lcov/tests and is
    # not needed at runtime. Its shell scripts pull in unwanted file-rdeps on
    # /bin/bash, /usr/bin/bash and /bin/env, so drop it from the package.
    rm -rf ${D}${datadir}/${BPN}/tests
    # The same goes for the examples.
    rm -rf ${D}${datadir}/${BPN}/example
}

RDEPENDS:${PN} += " \
    libjson-perl \
    perl \
    perl-module-compress-zlib \
    perl-module-constant \
    perl-module-cwd \
    perl-module-digest-md5 \
    perl-module-digest-sha \
    perl-module-errno \
    perl-module-file-basename \
    perl-module-file-copy \
    perl-module-file-find \
    perl-module-file-path \
    perl-module-file-spec \
    perl-module-file-spec-functions \
    perl-module-file-spec-unix \
    perl-module-file-temp \
    perl-module-filehandle \
    perl-module-getopt-long \
    perl-module-getopt-std \
    perl-module-list-util \
    perl-module-load \
    perl-module-metadata \
    perl-module-mro \
    perl-module-overload \
    perl-module-overload-numbers \
    perl-module-overloading \
    perl-module-parent \
    perl-module-pod-usage \
    perl-module-posix \
    perl-module-re \
    perl-module-safe \
    perl-module-scalar-util \
    perl-module-term-cap \
    perl-module-text-parsewords \
    perl-module-tie-hash \
"

RDEPENDS:${PN}:append:class-target = " \
    gcov \
    gcov-symlinks \
"

FILES:${PN}-doc += "${datadir}/${BPN}/html"

BBCLASSEXTEND = "native nativesdk"
