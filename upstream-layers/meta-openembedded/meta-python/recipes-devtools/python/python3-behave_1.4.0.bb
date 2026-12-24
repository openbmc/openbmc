SUMMARY = "A behavior-driven development framework, Python style"
HOMEPAGE = "https://github.com/behave/behave"
LICENSE = "BSD-2-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=1fca0a9c7e4e4148d675b4dafd5c1e80"

PV .= "+git${SRCREV}"
SRCREV = "b566aca44e77dfa54f16ba97d1973de30042d0e0"
SRC_URI += "git://github.com/behave/behave;branch=main;protocol=https"

UPSTREAM_CHECK_COMMITS = True


inherit python_setuptools_build_meta

DEPENDS += "python3-wheel-native"

RDEPENDS:${PN} += " \
    python3-cucumber-expressions \
    python3-cucumber-tag-expressions \
    python3-parse \
    python3-parse-type \
    python3-setuptools \
    "
