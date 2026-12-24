SUMMARY = "The multidict implementation"
DESCRIPTION = "Multidicts are useful for working with HTTP headers, URL query args etc."
HOMEPAGE = "https://github.com/aio-libs/multidict/"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=b5e9e27554f71f0f132919037cb967b2"

inherit pypi python_setuptools_build_meta ptest-python-pytest

SRC_URI[sha256sum] = "585b872616cf8b13fb406ade703174f8adc7787e947e2819ce7558cb6e56ae1c"

RDEPENDS:${PN}-ptest += " \
    python3-objgraph \
    python3-psutil \
    python3-pytest-cov \
    python3-pytest-codspeed \
"

do_install_ptest:append () {
    install -d ${D}${PTEST_PATH}/tools/
    install -m 0644 ${S}/tools/release_notes_md.py ${D}${PTEST_PATH}/tools/
    install -m 0644 ${S}/benchmarks/callgrind_driver.py ${D}${PYTHON_SITEPACKAGES_DIR}/
    install -m 0644 ${S}/benchmarks/benchmark.py ${D}${PYTHON_SITEPACKAGES_DIR}/
    install -m 0644 ${S}/benchmarks/callgrind_child.py ${D}${PYTHON_SITEPACKAGES_DIR}/
    install -m 0644 ${S}/benchmarks/istr.py ${D}${PYTHON_SITEPACKAGES_DIR}/
    install -m 0644 ${S}/benchmarks/operations.py ${D}${PYTHON_SITEPACKAGES_DIR}/
    install -m 0644 ${S}/benchmarks/render_tables.py ${D}${PYTHON_SITEPACKAGES_DIR}/
}

FILES:${PN}-ptest += "\
    ${PYTHON_SITEPACKAGES_DIR}/callgrind_driver.py \
    ${PYTHON_SITEPACKAGES_DIR}/benchmark.py \
    ${PYTHON_SITEPACKAGES_DIR}/callgrind_child.py \
    ${PYTHON_SITEPACKAGES_DIR}/istr.py \
    ${PYTHON_SITEPACKAGES_DIR}/operations.py \
    ${PYTHON_SITEPACKAGES_DIR}/render_tables.py \
"

BBCLASSEXTEND = "native nativesdk"
