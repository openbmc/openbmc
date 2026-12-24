SUMMARY = "Elliptic curve crypto in python including secp256k1, alt_bn128, and bls12_381"
HOMEPAGE = "https://github.com/ethereum/py_ecc"
SECTION = "devel/python"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3799286261cc175242ef1b9ef893a6ab"

SRC_URI[sha256sum] = "56aca19e5dc37294f60c1cc76666c03c2276e7666412b9a559fa0145d099933d"

inherit pypi setuptools3

RDEPENDS:${PN} += " \
    python3-eth-typing \
    python3-eth-utils \
"
