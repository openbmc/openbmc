SUMMARY = "Async http client/server framework"
DESCRIPTION = "Asynchronous HTTP client/server framework for asyncio and Python"
HOMEPAGE = "https://github.com/aio-libs/aiohttp"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=748073912af33aa59430d3702aa32d41"

SRC_URI[sha256sum] = "9d98cc980ecc96be6eb4c1994ce35d28d8b1f5e5208a23b421187d1209dbb7d1"

SRC_URI += " \
    file://CVE-2026-34993.patch \
    file://CVE-2026-47265.patch \
    file://CVE-2026-50269.patch \
    file://CVE-2026-54274.patch \
    file://CVE-2026-54275.patch \
    file://CVE-2026-54276.patch \
    file://CVE-2026-54277.patch \
    file://CVE-2026-54278.patch \
    file://CVE-2026-54279.patch \
    file://CVE-2026-54280.patch \
    file://CVE-2026-54273_p1.patch \
    file://CVE-2026-54273_p2.patch \
    file://CVE-2026-59881.patch \
    file://CVE-2026-69243.patch \
    file://CVE-2026-69244.patch \
    file://CVE-2026-111066_p1.patch \
    file://CVE-2026-111066_p2.patch \
    file://CVE-2026-111750.patch \
    file://CVE-2026-111749.patch \
    file://CVE-2026-111065.patch \
    file://CVE-2026-111748_p1.patch \
    file://CVE-2026-111748_p2.patch \
    file://CVE-2026-111063_p1.patch \
    file://CVE-2026-111063_p2.patch \
    file://CVE-2026-111064.patch \
    file://CVE-2026-123817_p1.patch \
    file://CVE-2026-123817_p2.patch \
    file://CVE-2026-128124.patch \
    file://CVE-2026-128125.patch \
    file://CVE-2026-128126.patch \
    file://CVE-2026-128127.patch \
    file://CVE-2026-128128.patch \
    file://CVE-2026-128129.patch \
    file://CVE-2026-128132.patch \
"

CVE_PRODUCT = "aiohttp:aiohttp"
CVE_STATUS[CVE-2026-128131] = "not-applicable-config: The current sources and recipe patches lack concatenated-member iteration in ZLibDecompressor and ZSTDDecompressor."
CVE_STATUS_GROUPS = "CVE_AIOHTTP_FIX_3_13_4"
CVE_AIOHTTP_FIX_3_13_4[status] = "fixed-version: fixed in 3.13.4"
CVE_AIOHTTP_FIX_3_13_4 = "CVE-2026-22815 CVE-2026-34513 CVE-2026-34514 \
CVE-2026-34515 CVE-2026-34516 CVE-2026-34517 CVE-2026-34518 CVE-2026-34519 \
CVE-2026-34520 CVE-2026-34525"

inherit python_setuptools_build_meta pypi 

DEPENDS = "python3-pkgconfig-native python3-cython-native"

do_configure:prepend() {
    cython3 -3 -Werror \
        -I ${S}/aiohttp \
        -o ${S}/aiohttp/_http_parser.c \
        ${S}/aiohttp/_http_parser.pyx

    cp ${S}/aiohttp/_websocket/reader_py.py \
        ${S}/aiohttp/_websocket/reader_c.py
    cython3 -3 -Werror \
        -I ${S}/aiohttp \
        -o ${S}/aiohttp/_websocket/reader_c.c \
        ${S}/aiohttp/_websocket/reader_c.py
}

PACKAGECONFIG ??= ""
PACKAGECONFIG[extras] = ",,,python3-aiodns python3-brotli"

RDEPENDS:${PN} = "\
    python3-aiohappyeyeballs \
    python3-aiosignal \
    python3-async-timeout \
    python3-attrs \
    python3-frozenlist \
    python3-misc \
    python3-multidict \
    python3-propcache \
    python3-yarl \
"

CFLAGS:append:toolchain-gcc:arm = " -flax-vector-conversions"

BBCLASSEXTEND = "native nativesdk"
