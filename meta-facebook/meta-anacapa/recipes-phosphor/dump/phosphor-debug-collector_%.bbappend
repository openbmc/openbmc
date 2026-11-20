FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

SRC_URI:append = "\
    file://amc-dreport \
    file://amd-bulk-telemetry \
"

do_install:append() {
    # collect amc's dreport
    install -m 0755 ${UNPACKDIR}/amc-dreport ${S}/tools/dreport.d/plugins.d/
    # collect AMD bulk telemetry from every AINIC
    install -m 0755 ${UNPACKDIR}/amd-bulk-telemetry ${S}/tools/dreport.d/plugins.d/
}
