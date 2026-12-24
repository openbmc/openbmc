SUMMARY = "S3 compatible object storage server"
DESCRIPTION = "Silo is a community maintained fork of the open source MinIO \
object storage server, with the web console. It keeps the MinIO S3 API and \
the MINIO_* configuration variables."
HOMEPAGE = "https://github.com/pgsty/silo"
SECTION = "net"

LICENSE = "AGPL-3.0-or-later"
LIC_FILES_CHKSUM = "file://src/${GO_IMPORT}/LICENSE;md5=eb1e647870add0502f8f010b19de32af"
require ${BPN}-licenses.inc

RELEASE_TIME = "07-00-00"
RELEASE_TAG = "RELEASE.${PV}T${RELEASE_TIME}Z"
SRC_URI = "git://github.com/pgsty/silo.git;protocol=https;branch=main;destsuffix=${GO_SRCURI_DESTSUFFIX};tag=${RELEASE_TAG}"
SRCREV = "ce33110a0f5b7a16a162846ade0e1b07117266c8"
require ${BPN}-go-mods.inc

UPSTREAM_CHECK_GITTAGREGEX = "^RELEASE\.(?P<pver>\d{4}-\d{2}-\d{2})T"

GO_IMPORT = "github.com/minio/minio"
GO_INSTALL = "${GO_IMPORT}"
GO_LINKSHARED = ""
CGO_ENABLED = "0"
# Without cgo, Go links PIE only on some arches (not arm, x86, riscv64)
GOBUILDFLAGS:remove:arm = "-buildmode=pie"
GOBUILDFLAGS:remove:x86 = "-buildmode=pie"
GOBUILDFLAGS:remove:riscv64 = "-buildmode=pie"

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
GOBUILDFLAGS:append = " -tags=kqueue"
GO_EXTRA_LDFLAGS = "-X ${GO_IMPORT}/cmd.Version=${PV}T${@d.getVar('RELEASE_TIME').replace('-', ':')}Z \
                    -X ${GO_IMPORT}/cmd.ReleaseTag=${RELEASE_TAG} \
                    -X ${GO_IMPORT}/cmd.CommitID=${SRCREV} \
                    -X ${GO_IMPORT}/cmd.ShortCommitID=${@d.getVar('SRCREV')[:12]}"

inherit go-mod go-mod-update-modules systemd useradd

USERADD_PACKAGES = "${PN}"
USERADD_PARAM:${PN} = "--system --home-dir ${localstatedir}/lib/silo --no-create-home --shell /sbin/nologin --user-group silo"

do_install() {
    install -d ${D}${bindir}
    install -m 0755 ${B}/${GO_BUILD_BINDIR}/minio ${D}${bindir}/silo

    install -d ${D}${sysconfdir}/default
    install -m 0644 ${S}/src/${GO_IMPORT}/silo.env ${D}${sysconfdir}/default/silo

    if ${@bb.utils.contains('DISTRO_FEATURES', 'systemd', 'true', 'false', d)}; then
        install -d ${D}${systemd_system_unitdir}
        install -m 0644 ${S}/src/${GO_IMPORT}/silo.service ${D}${systemd_system_unitdir}/silo.service
    fi
}

SYSTEMD_SERVICE:${PN} = "silo.service"
SYSTEMD_AUTO_ENABLE:${PN} = "disable"
CONFFILES:${PN} = "${sysconfdir}/default/silo"
