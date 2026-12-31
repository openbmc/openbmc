
SUMMARY = "CANopenTerm is a versatile software tool to analyse and \
          configure CANopen devices. \
          "
DESCRIPTION = "CANopenTerm is an open-source software tool designed for the \
              development, testing, and analysis of CANopen CC networks and \
              devices.  It extends its capabilities to support other CAN CC \
              protocols, including SAE J1939 and OBD-II. \
              "
HOMEPAGE = "https://canopenterm.de"
BUGTRACKER = "https://github.com/CANopenTerm/CANopenTerm/issues"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE.md;md5=8977ecf3af54da2a5271158cc969bd45"

DEPENDS = "canvenient cjson isocline libinih libsdl3 lua pocketpy \
           ${@'cmocka' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''} \
           "

SRC_URI = "git://github.com/CANopenTerm/CANopenTerm.git;protocol=https;branch=main;tag=v${PV} \
           file://run-ptest \
           "
SRCREV  = "786e89e5378f5b4cc9371029eda86ca0c3b76498"


inherit cmake ptest

EXTRA_OECMAKE += "-DUSE_SYSTEM_LIBS=ON"

# Upstream's BUILD_TESTS downloads its own copies of cmocka and other libraries
do_compile_ptest() {
    # These two test pocketpy 2.2.0 features that pocketpy 2.2.1 removed
    sed -i -e '/cmocka_unit_test(test_python_920_picoterm)/d' \
        -e '/cmocka_unit_test(test_python_990_extras)/d' ${S}/src/tests/run_unit_tests.c
    # SDL's clock ignores NTP slewing but nanosleep() does not, so 100 ms can read up to 6% short
    sed -i -e 's/elapsed >= 100000000ull/elapsed >= 90000000ull/' ${S}/src/tests/test_os.c
    # test_dict_lookup() has 100000 lines and takes clang 18 minutes: split it
    awk '/^    assert_string_equal\(dict_lookup\(/ && ++c % 200 == 0 {
            f = "test_dict_lookup_" c / 200
            print "    void " f "(void** state);\n    " f "(state);\n}\n\nvoid " f "(void** state)\n{\n    (void)state;"
        }
        { print }' ${S}/src/tests/test_dict.c > ${B}/test_dict_split.c
    ${CC} ${CFLAGS} ${LDFLAGS} -DLUA_USE_LINUX \
        -I${STAGING_INCDIR}/cjson -I${S}/src -I${S}/src/api -I${S}/src/codb2json -I${S}/src/core -I${S}/src/os -I${S}/src/widget -I${S}/src/tests \
        $(ls ${S}/src/tests/*.c | grep -v /test_dict.c) ${B}/test_dict_split.c ${S}/src/codb2json/codb2json.c -o ${B}/run_unit_tests \
        -Wl,--wrap=can_read -Wl,--wrap=can_write ${B}/libcore.a \
        -lcmocka -lSDL3 -lCANvenient -lcjson -llua -linih -lisocline -lpocketpy -lreadline -lhistory -lm
}

do_install_ptest() {
    install -m 0755 ${B}/run_unit_tests ${D}${PTEST_PATH}/
    cp -r --no-preserve=ownership ${S}/export/* ${D}${PTEST_PATH}/
}

FILES:${PN} += "${bindir}/CANopenTerm ${bindir}/codb2json ${datadir}"

RDEPENDS:${PN} = "canvenient cjson libinih libsdl3 lua pocketpy"
