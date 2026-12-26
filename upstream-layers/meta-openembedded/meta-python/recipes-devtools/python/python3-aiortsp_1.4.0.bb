SUMMARY = "Asyncio-based RTSP library, useful to receive video streams"
DESCRIPTION = "aiortsp is an RTSP client library on top of asyncio. It controls sessions and receives RTP streams, for example from network cameras."
HOMEPAGE = "https://github.com/marss/aiortsp"
LICENSE = "LGPL-3.0-only"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3000208d539ec061b899bce1d9ce9404"

SRC_URI[sha256sum] = "6c2ae08ba78fd9b939a281365fdc323896ae5453c3e2c3c1c3dd43efb120928e"

inherit pypi setuptools3 ptest-python-pytest

RDEPENDS:${PN} += "\
    python3-asyncio \
    python3-dpkt (>=1.9) \
    python3-json \
    python3-logging \
    python3-netclient \
"

RDEPENDS:${PN}-ptest += "python3-pytest-asyncio"
