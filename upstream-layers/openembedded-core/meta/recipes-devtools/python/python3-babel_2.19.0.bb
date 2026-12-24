SUMMARY = "A collection of tools for internationalizing Python applications"
DESCRIPTION = "\
Babel is a Python library that provides an integrated collection of \
utilities that assist with internationalizing and localizing Python \
applications, in particular web-based applications. It includes the \
Unicode CLDR locale data."
HOMEPAGE = "https://babel.pocoo.org/"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=a2b86daab39fdb8ce59d97e9fecc90ee"

SRC_URI[sha256sum] = "fddd2cbbbac7c299af3c2880be23609c331bd94f0912baca6cb0abfe054dfc27"

SRC_URI += "file://0001-Fix-required-hatchling-version-1490.patch \
            file://0002-tests-make-freezegun-optional.patch \
            "

inherit pypi python_hatchling ptest-python-pytest

CVE_PRODUCT = "pocoo:babel"

S = "${UNPACKDIR}/babel-${PV}"

RDEPENDS:${PN} += "\
    python3-codecs \
    python3-difflib \
    python3-netserver \
    python3-numbers \
    python3-pickle \
    python3-shell \
    python3-threading \
    python3-zoneinfo \
"

# The benchmarks are not collected by pytest and need a benchmark plugin.
# pyproject.toml has the pytest configuration (markers, warning filters),
# conftest.py keeps pytest out of tests/messages/data and collects the
# doctests. Some tests read babel/ from the source tree, so link it to the
# installed package.
do_install_ptest:append() {
    rm -rf ${D}${PTEST_PATH}/tests/benchmarks
    install -m 0644 ${S}/pyproject.toml ${S}/conftest.py ${D}${PTEST_PATH}/
    ln -sr ${D}${PYTHON_SITEPACKAGES_DIR}/babel ${D}${PTEST_PATH}/babel
}

# freezegun (meta-python) is optional: the tests that need it are skipped.
RDEPENDS:${PN}-ptest += "\
    python3-jinja2 \
    python3-setuptools \
    tzdata \
"

BBCLASSEXTEND = "native nativesdk"
