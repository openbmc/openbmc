DESCRIPTION = "Fast, simple object-to-object and broadcast signaling."
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=42cd19c88fc13d1307a4efd64ee90e4e"

SRC_URI += "file://0001-Add-asyncio-fixture-to-test_async_receiver.patch"
SRC_URI += "file://0001-pyproject.toml-allow-building-with-flit_core-4.patch"
SRC_URI[sha256sum] = "b4ce2265a7abece45e7cc896e98dbebe6cead56bcf805a3d23136d145f5445bf"

inherit pypi python_flit_core ptest-python-pytest

RDEPENDS:${PN} += "\
        python3-asyncio \
"
RDEPENDS:${PN}-ptest += "\
        python3-pytest-asyncio \
"
