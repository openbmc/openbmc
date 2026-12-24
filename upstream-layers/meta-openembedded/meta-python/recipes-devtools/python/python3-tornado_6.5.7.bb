SUMMARY  = "Tornado is an open source version of the scalable, non-blocking web server and tools that power FriendFeed."
DESCRIPTION = "Tornado is a Python web framework and asynchronous networking library, originally developed at FriendFeed. \
By using non-blocking network I/O, Tornado can scale to tens of thousands of open connections, making it ideal for long \
polling, WebSockets, and other applications that require a long-lived connection to each user."
HOMEPAGE = "https://www.tornadoweb.org/en/stable/"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57"

SRC_URI[sha256sum] = "66c513a76cda70d53907bc27cf1447557699c2e95aa48ba27a442ff61c3ddfc2"

SRC_URI += "file://CVE-2026-91990.patch \
            file://CVE-2026-82397.patch \
            file://CVE-2026-91991.patch \
            file://CVE-2026-103261.patch \
            file://CVE-2026-103262.patch \
            file://CVE-2026-103263.patch \
            file://CVE-2026-103263-dependent.patch \
            file://CVE-2026-115927.patch \
            file://CVE-2026-116577_p1.patch \
            file://CVE-2026-116577_p2.patch \
            file://CVE-2026-116577_p3.patch \
            file://CVE-2026-116578_p1.patch \
            file://CVE-2026-116578_p2.patch \
            file://CVE-2026-116578_p3.patch \
            file://CVE-2026-123535_p1.patch \
            file://CVE-2026-123535_p2.patch \
            file://CVE-2026-123535_p3.patch \
            file://CVE-2026-123534_p1.patch \
            file://CVE-2026-123534_p2.patch \
            file://CVE-2026-123534_p3.patch \
            file://CVE-2026-126347.patch \
"

inherit pypi python_setuptools_build_meta

# Requires _compression which is currently located in misc
RDEPENDS:${PN} += " \
    python3-asyncio \
    python3-certifi \
    python3-compression \
    python3-ctypes \
    python3-email \
    python3-html \
    python3-json \
    python3-misc \
    python3-multiprocessing \
    python3-numbers \
    python3-pkgutil \
    python3-pycurl \
    python3-threading \
    python3-unittest \
"

RDEPENDS:${PN}-test += "python3-unittest"

PACKAGES =+ "\
    ${PN}-test \
"

FILES:${PN}-test = " \
    ${PYTHON_SITEPACKAGES_DIR}/*/test \
"

CVE_PRODUCT = "tornadoweb:tornado"

BBCLASSEXTEND  += "native nativesdk"

CVE_STATUS[CVE-2026-49853] = "fixed-version: fixed since v6.5.6"
CVE_STATUS[CVE-2026-49854] = "fixed-version: fixed since v6.5.6"
CVE_STATUS[CVE-2026-49855] = "fixed-version: fixed since v6.5.6"
CVE_STATUS[CVE-2026-137540] = "not-applicable-platform: Windows-specific"
