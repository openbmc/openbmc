SUMMARY = "Simple WebSocket server and client for Python"
HOMEPAGE = "https://code.miguelgrinberg.com/miguelgrinberg/simple-websocket"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=9d272c9fe2437531b5bbecf4fcc82e24"

inherit pypi python_setuptools_build_meta ptest-python-pytest

SRC_URI[sha256sum] = "2677e5cb6046e77772aa4b286a6fafb05cadbcf62f260b9115d62990ee866682"

RDEPENDS:${PN} += " \
    python3-asyncio \
    python3-io \
    python3-wsproto \
"

RDEPENDS:${PN}-ptest += " \
    python3-pytest-asyncio \
"
