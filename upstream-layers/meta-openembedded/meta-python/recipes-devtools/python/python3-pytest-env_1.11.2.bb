SUMMARY = "pytest plugin that allows you to add environment variables."
HOMEPAGE = "https://github.com/pytest-dev/pytest-env"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=b70ef84b3d8d608b13b0287ed49df651"
RECIPE_MAINTAINER = "Tom Geelen <t.f.g.geelen@gmail.com>"

DEPENDS = "python3-hatch-fancy-pypi-readme-native python3-hatch-vcs-native python3-hatchling-native python3-python-sbom-backend-native python3-python-sbom-native"
SRC_URI[sha256sum] = "c5f77ab5512351059ab8d49e163e13207ca31bb36355a07ae590cc813fdbe0ba"

inherit pypi python_hatchling ptest-python-pytest

RDEPENDS:${PN} += "python3-pytest python3-python-dotenv python3-tomllib"

RDEPENDS:${PN}-ptest += " \
    python3-covdefaults \
    python3-coverage \
    python3-pytest-mock \
    python3-python-dotenv \
"
