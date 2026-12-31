DESCRIPTION = "Python SQL toolkit and Object Relational Mapper that gives \
application developers the full power and flexibility of SQL"
HOMEPAGE = "https://www.sqlalchemy.org/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=53a9111717b305b0fae0d704a24925c3"

SRC_URI += "file://0001-pyproject.toml-accept-Cython-3.2.patch"
SRC_URI[sha256sum] = "fea5643722303be9cd9a9bb18924fb451046522d3a83d9b1dea118411575b182"

inherit pypi python_setuptools_build_meta cython

# Fail instead of silently building the pure Python fallback
export REQUIRE_SQLALCHEMY_CEXT = "1"

RDEPENDS:${PN} += " \
    python3-asyncio \
    python3-compression \
    python3-json \
    python3-logging \
    python3-netclient \
    python3-numbers \
    python3-pickle \
    python3-profile \
    python3-threading \
    python3-typing-extensions \
    python3-greenlet \
"

CVE_PRODUCT = "sqlalchemy"

BBCLASSEXTEND = "native nativesdk"
