require libxcrypt.inc

inherit ptest

SRC_URI += "file://run-ptest"

do_compile_ptest() {
    oe_runmake check TESTS=
}

do_install_ptest() {
    install -d ${D}${PTEST_PATH}/test
    for t in $(makefile-getvar ${B}/Makefile TESTS); do
        ${B}/libtool --mode=install install -m 0755 ${B}/$t ${D}${PTEST_PATH}/test/
    done
}
