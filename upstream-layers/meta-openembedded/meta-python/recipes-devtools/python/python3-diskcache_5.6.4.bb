DESCRIPTION = "Disk Cache -- Disk and file backed persistent cache."
HOMEPAGE = "https://www.grantjenks.com/docs/diskcache/"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=c60ef82f0f40155453f6d5f2c94b6e8e"

SRC_URI[sha256sum] = "2aef168044f9ca1323b7771423b60f63af912430795f82e868891bf4f2f0a21c"


inherit pypi setuptools3

RDEPENDS:${PN} = "\
    python3-json \
    python3-pickle \
    python3-sqlite3 \
    python3-core \
    python3-io \
    python3-compression \
    python3-threading \
"

CLEANBROKEN = True
