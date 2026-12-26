SUMMARY = "Asyncio PostgreSQL driver"
DESCRIPTION = "asyncpg is a PostgreSQL client library for asyncio. It implements the binary protocol of the server directly."
HOMEPAGE = "https://github.com/MagicStack/asyncpg"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=813b34b25fe7db380a4467c87e5728c9"

SRC_URI += "file://run-ptest"
SRC_URI[sha256sum] = "45e64e56714d888330b884aad1dfb363d0bf43fb343e3d1a8968525f3bade478"

DEPENDS += "python3-packaging-native"

inherit pypi python_setuptools_build_meta cython ptest-python-pytest

RDEPENDS:${PN} += "\
    python3-asyncio \
    python3-json \
    python3-logging \
    python3-netclient \
"
RDEPENDS:${PN}-ptest += "\
    postgresql \
    postgresql-contrib \
    postgresql-timezone \
    python3-distro \
"
