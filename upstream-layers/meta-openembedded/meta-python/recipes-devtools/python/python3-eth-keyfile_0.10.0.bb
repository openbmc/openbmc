SUMMARY = "A library for handling the encrypted keyfiles used to store ethereum private keys."
HOMEPAGE = "https://github.com/ApeWorX/eth-keyfile"
SECTION = "devel/python"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=d3f53e7cc5bf80b16eff1f4a38c73182"

SRC_URI[sha256sum] = "3003b20000d68203e8fbf45456851a524f859a7432d2fae73be4a9aebeb4b8e1"

inherit pypi python_setuptools_build_meta

DEPENDS += "python3-setuptools-scm-native python3-wheel-native"

RDEPENDS:${PN} += " \
    python3-eth-keys \
    python3-eth-typing \
    python3-eth-utils \
    python3-py-ecc \
    python3-pycryptodome \
"
