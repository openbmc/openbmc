SUMMARY = "Pidfile featuring stale detection and file-locking, can also \
be used as context-manager or decorator"
HOMEPAGE = "https://github.com/trbs/pid/"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=83d53cbd3105063f20305bc313464e29"

SRC_URI[sha256sum] = "b9493cb927de1bd67217b73b72bcf7b811abb2e819f216020d67c1dd391d5356"

inherit pypi setuptools3

RDEPENDS:${PN} += "python3-fcntl python3-logging python3-io"
