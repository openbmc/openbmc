SUMMARY = "MessagePack (de)serializer"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://COPYING;md5=cd9523181d9d4fbf7ffca52eaa2a5751"

inherit pypi python_setuptools_build_meta ptest-python-pytest cython

PTEST_PYTEST_DIR = "test"

SRC_URI += "file://CVE-2026-57585.patch"
SRC_URI[sha256sum] = "3b60763c1373dd60f398488069bcdc703cd08a711477b5d480eecc9f9626f47e"

# Regenerate the sdist's C from the patched Cython source.
do_configure:prepend() {
    cd ${S}
    cython3 msgpack/_cmsgpack.pyx
}

RDEPENDS:${PN}:append:class-target = " \
    python3-io \
"

BBCLASSEXTEND = "native nativesdk"
