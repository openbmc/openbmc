SUMMARY = "Command line client for S3 compatible object storage"
DESCRIPTION = "mcli is the PGSTY maintained fork of the MinIO client (mc), a \
replacement for ls, cp, mkdir, diff and rsync for filesystems and S3 \
compatible object storage."
HOMEPAGE = "https://github.com/pgsty/mc"
SECTION = "net"

LICENSE = "AGPL-3.0-or-later"
LIC_FILES_CHKSUM = "file://src/${GO_IMPORT}/LICENSE;md5=eb1e647870add0502f8f010b19de32af"
require ${BPN}-licenses.inc

RELEASE_TAG = "RELEASE.${PV}T00-00-00Z"
SRC_URI = "git://github.com/pgsty/mc.git;protocol=https;branch=main;destsuffix=${GO_SRCURI_DESTSUFFIX};tag=${RELEASE_TAG}"
SRCREV = "81296ef3fe79c95bd906641429ed2fdb1278a020"
require ${BPN}-go-mods.inc

UPSTREAM_CHECK_GITTAGREGEX = "^RELEASE\.(?P<pver>\d{4}-\d{2}-\d{2})T"

GO_IMPORT = "github.com/minio/mc"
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
GO_EXTRA_LDFLAGS = "-X ${GO_IMPORT}/cmd.Version=${PV}T00:00:00Z \
                    -X ${GO_IMPORT}/cmd.ReleaseTag=${RELEASE_TAG} \
                    -X ${GO_IMPORT}/cmd.CommitID=${SRCREV} \
                    -X ${GO_IMPORT}/cmd.ShortCommitID=${@d.getVar('SRCREV')[:12]}"

inherit go-mod go-mod-update-modules

# Installed as mcli (like the PGSTY packages) since mc is Midnight Commander
do_install() {
    install -d ${D}${bindir}
    install -m 0755 ${B}/${GO_BUILD_BINDIR}/mc ${D}${bindir}/mcli
}
