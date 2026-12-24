SUMMARY = "Concurrently detect the minimum Python versions needed to run code"
HOMEPAGE = "https://github.com/netromdk/vermin"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=0303dc5537dcc0e24a5b259af6fc0bf4"

SRC_URI[sha256sum] = "ea3e7aab97a77544d416d64bf3827950ef88d74c288736fdf366a87190874b43"

inherit pypi python_setuptools_build_meta

DEPENDS += "python3-wheel-native"
