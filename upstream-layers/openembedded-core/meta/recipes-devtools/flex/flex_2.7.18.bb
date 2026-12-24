SUMMARY = "Flex (The Fast Lexical Analyzer)"
DESCRIPTION = "Flex is a fast lexical analyser generator.  Flex is a tool for generating programs that recognize \
lexical patterns in text."
HOMEPAGE = "http://sourceforge.net/projects/flex/"
SECTION = "devel"
LICENSE = "BSD-3-Clause AND LGPL-2.0-or-later"
LICENSE:${PN}-libfl = "BSD-3-Clause"

DEPENDS = "${@'bison-native flex-native' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''}"
BBCLASSEXTEND = "native nativesdk"

LIC_FILES_CHKSUM = "file://COPYING;md5=2bd5c4986acf2ffb98ed66dc59d8e967 \
                    file://src/gettext.h;beginline=1;endline=17;md5=9c05dda2f58d89b850c399cf22e1a00c"

SRC_URI = "${GITHUB_BASE_URI}/download/v${PV}/flex-${PV}.tar.gz \
           file://run-ptest \
           file://0001-names_compat.nc-skip-the-test-when-the-C-compiler-cann.patch \
           "

SRC_URI[sha256sum] = "c4c3c44ba8b8688b5004224a4667ba86a5a896b513ed67559bc63f474e58f261"

GITHUB_BASE_URI = "https://github.com/westes/flex/releases"

# https://github.com/westes/flex/issues/414
CVE_STATUS[CVE-2019-6293] = "upstream-wontfix: \
there is stack exhaustion but no bug and it is building the \
parser, not running it, effectively similar to a compiler ICE. Upstream no plans to address this."

inherit autotools gettext texinfo ptest github-releases

M4 = "${bindir}/m4"
M4:class-native = "${STAGING_BINDIR_NATIVE}/m4"
EXTRA_OECONF += "ac_cv_path_M4=${M4} ac_cv_func_reallocarray=no"

# stage1flex is built for the build host and runs m4 while the build is still in
# progress. Tell it to use the native m4 (flex honors the M4 environment variable)
# instead of the target/SDK path that configure hardcodes into config_for_build.h.
EXTRA_OEMAKE += "m4=${STAGING_BINDIR_NATIVE}/m4 M4=${STAGING_BINDIR_NATIVE}/m4"

EXTRA_OEMAKE += "${@'FLEX=${STAGING_BINDIR_NATIVE}/flex' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''}"

do_install:append:class-native() {
	create_wrapper ${D}/${bindir}/flex M4=${M4}
}

do_install:append:class-nativesdk() {
	create_wrapper ${D}/${bindir}/flex M4=${M4}
}

PACKAGES =+ "${PN}-libfl"

FILES:${PN}-libfl = "${libdir}/libfl.so.* ${libdir}/libfl_pic.so.*"

RDEPENDS:${PN} += "m4"
RDEPENDS:${PN}-ptest += "bash gawk make"

do_compile_ptest() {
	oe_runmake -C ${B}/tests $(makefile-getvar ${B}/tests/Makefile TESTS)
}

do_install_ptest() {
	mkdir -p ${D}${PTEST_PATH}/build-aux/
	cp ${S}/build-aux/test-driver ${D}${PTEST_PATH}/build-aux/
	cp -r ${S}/tests/* ${D}${PTEST_PATH}
	cp -r ${B}/tests/* ${D}${PTEST_PATH}
	sed -e 's,--sysroot=${STAGING_DIR_TARGET},,g' \
	    -e 's|${DEBUG_PREFIX_MAP}||g' \
	    -e 's:${HOSTTOOLS_DIR}/::g' \
	    -e 's:\(^LDFLAGS_FOR_BUILD =\).*:\1:g' \
	    -e 's:\(^CC_FOR_BUILD =\).*:\1:g' \
	    -e 's:\(^CPP_FOR_BUILD =\).*:\1:g' \
	    -e 's:${RECIPE_SYSROOT_NATIVE}::g' \
	    -e 's:${BASE_WORKDIR}/${MULTIMACH_TARGET_SYS}::g' \-e 's/^Makefile:/_Makefile:/' \
	    -e 's/^srcdir = \(.*\)/srcdir = ./' -e 's/^top_srcdir = \(.*\)/top_srcdir = ./' \
	    -e 's/^builddir = \(.*\)/builddir = ./' -e 's/^top_builddir = \(.*\)/top_builddir = ./' \
	    -e 's:${UNINATIVE_LOADER}:${base_bindir}/false:g' \
	    -i ${D}${PTEST_PATH}/Makefile
	# The generated test scripts embed the path of the flex used to build them
	sed -i -e 's:${RECIPE_SYSROOT_NATIVE}::g' ${D}${PTEST_PATH}/test-yydecl-*.sh
}
# The uninative loader is different on i386 & x86_64 hosts. Since it is only
# being replaced with /bin/false anyway, it doesn't need to be part of the task
# hash
do_install_ptest[vardepsexclude] += "UNINATIVE_LOADER"

# Not Apache Flex, or Adobe Flex, or IBM Flex.
CVE_PRODUCT = "flex_project:flex westes:flex"
