SUMMARY = "CLI for working with TOML files"
HOMEPAGE = "https://tomcli.gtmx.me"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3c5eb6b1eb58832012789763a45d051f"

SRC_URI[sha256sum] = "b83bd0cdb8d8a9dd2d60a79840a24b56782b831e7d51ad8b1e74be300a6d6197"

inherit pypi python_flit_core ptest-python-pytest

RDEPENDS:${PN} = "python3-click python3-tomlkit"

# NOTE: There are lots of skips in the ptest from tomli and tomli_w
# but we only care about the tomlkit backend.

BBCLASSEXTEND = "native nativesdk"
