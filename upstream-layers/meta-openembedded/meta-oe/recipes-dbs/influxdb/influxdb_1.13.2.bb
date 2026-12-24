DESCRIPTION = "InfluxDB is a time series database designed to handle high write and query loads."
HOMEPAGE = "https://www.influxdata.com/products/influxdb-overview/"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://src/${GO_IMPORT}/LICENSE;md5=f39a8d10930fb37bd59adabb3b9d0bd6"
require ${BPN}-licenses.inc

SRC_URI = "\
    git://${GO_IMPORT};protocol=https;branch=1.13;tag=v${PV};destsuffix=${GO_SRCURI_DESTSUFFIX} \
    file://influxdb \
    file://influxdb.conf \
"
require ${BPN}-go-mods.inc

SRCREV = "64ccba8d279e45a625d6b94873209de7335ba6e5"

# 2.x and 3.x are separate rewrites; this recipe tracks the 1.x series
UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>1\.\d+\.\d+)$"

GO_IMPORT = "github.com/influxdata/influxdb"
GO_INSTALL = "\
    ${GO_IMPORT}/cmd/influx \
    ${GO_IMPORT}/cmd/influxd \
"

inherit go-mod pkgconfig systemd update-rc.d useradd

# The Flux query engine is Rust code linked in through cgo (#cgo pkg-config: flux)
DEPENDS += "libflux"

# go -linkshared fails for influxd: cannot target DYNIMPORT sym in section-relative reloc
GO_LINKSHARED = ""

# Extract every module in LIC_FILES_CHKSUM from the module cache, also those
# only built on other arches, so do_populate_lic finds all license files
python go_extract_lic_modules() {
    import os, re, zipfile
    cache = d.getVar('GOMODCACHE')
    for mod in sorted(set(re.findall(r'pkg/mod/([^;@]+@[^/;]+)', d.getVar('LIC_FILES_CHKSUM')))):
        if os.path.isdir(os.path.join(cache, mod)):
            continue
        path, ver = mod.split('@')
        with zipfile.ZipFile(os.path.join(cache, 'cache/download', path, '@v', ver + '.zip')) as zf:
            zf.extractall(cache)
}
do_compile[prefuncs] += "go_extract_lic_modules"

INITSCRIPT_PACKAGES = "${PN}"
INITSCRIPT_NAME = "influxdb"
INITSCRIPT_PARAMS = "defaults"

SYSTEMD_SERVICE:${PN} = "influxdb.service"

USERADD_PACKAGES = "${PN}"
USERADD_PARAM:${PN} = "--system -d /var/lib/influxdb -m -s /bin/nologin influxdb"

do_install:prepend() {
    test -e ${B}/src/${GO_IMPORT}/build.py && rm ${B}/src/${GO_IMPORT}/build.py
    test -e ${B}/src/${GO_IMPORT}/build.sh && rm ${B}/src/${GO_IMPORT}/build.sh
    rm -rf ${B}/src/${GO_IMPORT}/Dockerfile*
    rm -rf ${B}/src/${GO_IMPORT}/scripts/ci
}

do_install:append() {
    install -d ${D}${sysconfdir}/influxdb
    install -m 0644 ${UNPACKDIR}/influxdb.conf ${D}${sysconfdir}/influxdb
    chown -R root:influxdb ${D}${sysconfdir}/influxdb

    install -d ${D}${sysconfdir}/init.d
    install -m 0755 ${UNPACKDIR}/influxdb ${D}${sysconfdir}/init.d/influxdb

    if [ "${@bb.utils.filter('DISTRO_FEATURES', 'systemd', d)}" ] ; then
        install -d ${D}${systemd_unitdir}/system
        install -m 0644 ${S}/src/${GO_IMPORT}/.circleci/packages/influxdb/fs/lib/systemd/system/influxdb.service ${D}${systemd_system_unitdir}/influxdb.service
        install -d ${D}${libdir}/influxdb/scripts
        install -m 0755 ${S}/src/${GO_IMPORT}/.circleci/packages/influxdb/fs/usr/lib/influxdb/scripts/influxd-systemd-start.sh ${D}${libdir}/influxdb/scripts/influxd-systemd-start.sh
    fi
    rm -rf ${D}${libdir}/go/src/${GO_IMPORT}/.circleci

    # TODO chown
}

FILES:${PN} += "${libdir}/influxdb/scripts/influxd-systemd-start.sh"

RDEPENDS:${PN} = "bash"
RDEPENDS:${PN}-dev = "bash"

CVE_STATUS[CVE-2019-10329] = "cpe-incorrect: Version does not match and only the Jenkins plugin is affected."
CVE_STATUS[CVE-2024-30896] = "not-applicable-config: vulnerability only exists in version 2.x"
