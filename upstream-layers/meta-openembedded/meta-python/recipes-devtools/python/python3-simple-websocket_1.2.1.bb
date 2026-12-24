SUMMARY = "Simple WebSocket server and client for Python"
HOMEPAGE = "https://code.miguelgrinberg.com/miguelgrinberg/simple-websocket"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=9d272c9fe2437531b5bbecf4fcc82e24"

inherit pypi python_setuptools_build_meta ptest-python-pytest

SRC_URI[sha256sum] = "f2a6041bbef09314e3d9a750c073d883a97712b18b9a6398575519cedf73c023"

RDEPENDS:${PN} += " \
    python3-asyncio \
    python3-io \
    python3-wsproto \
"

RDEPENDS:${PN}-ptest += " \
    python3-pytest-asyncio \
"
