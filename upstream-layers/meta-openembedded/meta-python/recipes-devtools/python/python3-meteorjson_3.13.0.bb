SUMMARY = "Fast JSON library for Python, a patched fork of orjson"
DESCRIPTION = "meteorjson is a fork of orjson by Trail of Bits with fixes \
for orjson vulnerabilities that have no fixed orjson release. It has the \
orjson API under the meteorjson module name; python3-meteorjson-orjson \
makes 'import orjson' use it."
HOMEPAGE = "https://github.com/trailofbits/meteorjson"
LICENSE = "MPL-2.0 AND (Apache-2.0 OR MIT)"
LIC_FILES_CHKSUM = " \
    file://LICENSE-APACHE;md5=1836efb2eb779966696f473ee8540542 \
    file://LICENSE-MIT;md5=b377b220f43d747efdec40d69fcaa69d \
    file://LICENSE-MPL-2.0;md5=48a3fe23ed1353e0995dadfda05ffdb6 \
"

SRCREV = "bdfa9aea7d3fc5b83f776465f6f19f447631c641"
PYPI_SRC_URI = "git://github.com/trailofbits/meteorjson;protocol=https;branch=main;tag=v${PV};destsuffix=meteorjson-${PV}"

CVE_PRODUCT = "meteorjson"

require ${BPN}-crates.inc

inherit pypi python_maturin cargo-update-recipe-crates ptest-python-pytest

SRC_URI += "\
    file://0001-Guard-avx512-module-with-x86-target-cfg.patch \
    file://0002-Guard-x86-feature-detection-macro-in-pystrref-object.patch \
    file://0003-test-run-deep-loads-in-a-64-KiB-worker-thread-after-.patch \
"
DEPENDS += "python3-maturin-native"

do_compile:prepend() {
    sed -i "/panic = \"abort\"/d" ${S}/Cargo.toml
}

do_install_ptest:append() {
    install -d ${D}${PTEST_PATH}/data
    cp -R --no-dereference --preserve=mode,links ${S}/data/* ${D}${PTEST_PATH}/data/
    install -d ${D}${PTEST_PATH}/test
    cp -R --no-dereference --preserve=mode,links ${S}/test/* ${D}${PTEST_PATH}/test/
    # Same exclusions as python3-orjson: test_dict_empty needs ~900MB of
    # RAM and test_fake.py loads Faker with 9 locales, too much for the
    # qemu ptest target.
    sed -i \
        -e "/--automake/ s/$/ --ignore=test\/test_fake.py -k 'not test_dict_empty'/" \
        ${D}${PTEST_PATH}/run-ptest
}

RDEPENDS:${PN}-ptest += "\
    python3-dateutil \
    python3-dateutil-zoneinfo \
    python3-faker \
    python3-numpy \
    python3-pendulum \
    python3-psutil \
    python3-pytz \
    python3-tzdata \
"

BBCLASSEXTEND = "native nativesdk"
