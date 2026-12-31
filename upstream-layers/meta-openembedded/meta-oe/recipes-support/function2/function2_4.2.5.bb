SUMMARY = "Improved drop-in replacement for std::function"
DESCRIPTION = "Provides improved implementations of std::function."
HOMEPAGE = "https://naios.github.io/function2"
LICENSE = "BSL-1.0"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=e4224ccaecb14d942c71d31bef20d78c"
SRCREV_function2 = "496c20fede5378190fff471fcd7ee3d8705e5096"
SRCREV_googletest = "7d955430d1f5fa3652000e407f2a46a9bfccbca3"
SRCREV_FORMAT = "function2_googletest"

SRC_URI = "git://github.com/Naios/function2;branch=master;protocol=https;name=function2;tag=${PV} \
           git://github.com/google/googletest.git;branch=main;protocol=https;name=googletest;destsuffix=${BB_GIT_DEFAULT_DESTSUFFIX}/test/googletest \
           file://run-ptest \
           "

inherit cmake ptest

EXTRA_OECMAKE += "-DBUILD_TESTING=${@'ON' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED')) else 'OFF'}"

# Installs some data to incorrect top-level /usr directory
do_install:append() {
	mkdir -p ${D}/${datadir}/function2
	mv ${D}/${prefix}/Readme.md ${D}/${datadir}/function2/
	mv ${D}/${prefix}/LICENSE.txt ${D}/${datadir}/function2/
}

do_install_ptest() {
	install -m 0755 ${B}/test/function2_tests ${D}${PTEST_PATH}/
}
