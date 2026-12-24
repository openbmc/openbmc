SUMMARY = "efficient arrays of booleans -- C extension"
DESCRIPTION = "A high-level Python efficient arrays of booleans -- C extension"
HOMEPAGE = "https://github.com/ilanschnell/bitarray"
LICENSE = "PSF-2.0"
LIC_FILES_CHKSUM = "file://PKG-INFO;beginline=8;endline=8;md5=6abe80c028e4ee53045a33ae807c64fd"

SRC_URI[sha256sum] = "b022a531f1010e01f9d7336760243429684f05e2499d5c4c2ce29edb08f30e53"

inherit python_setuptools_build_meta pypi

BBCLASSEXTEND = "native nativesdk"
