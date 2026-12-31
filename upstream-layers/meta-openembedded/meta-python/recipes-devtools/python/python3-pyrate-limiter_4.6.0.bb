SUMMARY = "Rate limiter using the leaky bucket algorithm"
DESCRIPTION = "PyrateLimiter limits the rate of function calls and requests with the leaky bucket algorithm. It keeps its state in memory, SQLite, Redis or PostgreSQL."
HOMEPAGE = "https://github.com/vutran1710/PyrateLimiter"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=70f2270b882e7ad0d2faf8c30a4fab4f"

SRC_URI[sha256sum] = "9530258e021193e776ff348a95106c88569e033fa43248e5fc484959ae9d4b40"

PYPI_PACKAGE = "pyrate_limiter"

inherit pypi python_hatchling ptest-python-pytest

DEPENDS += "\
    python3-dunamai-native \
    python3-jinja2-native \
    python3-tomlkit-native \
    python3-uv-dynamic-versioning-native \
"

RDEPENDS:${PN} += "\
    python3-asyncio \
    python3-logging \
    python3-multiprocessing \
    python3-sqlite3 \
"

RDEPENDS:${PN}-ptest += "\
    python3-aiohttp \
    python3-filelock \
    python3-httpx \
    python3-httpx2 \
    python3-pytest-asyncio \
    python3-requests \
"

# The pytest configuration lives in pyproject.toml.
do_install_ptest:append() {
    install -m 0644 ${S}/pyproject.toml ${D}${PTEST_PATH}/
}
