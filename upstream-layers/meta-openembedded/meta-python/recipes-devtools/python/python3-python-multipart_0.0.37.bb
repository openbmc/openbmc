SUMMARY = "A streaming multipart parser for Python"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=3b83ef96387f14655fc854ddc3c6bd57"

SRC_URI[sha256sum] = "fb853e2f2e160cd6139a296c638bb656ab78c5fd37ae07b73e50801b7d936808"

inherit pypi python_hatchling ptest-python-pytest

DEPENDS += " \
    python3-dunamai-native \
    python3-jinja2-native \
    python3-tomlkit-native \
    python3-uv-dynamic-versioning-native \
"

# The sdist has no VCS metadata; pin the version instead of the 0.0.0 fallback
export UV_DYNAMIC_VERSIONING_BYPASS = "${PV}"

CVE_PRODUCT = "python-multipart"

RDEPENDS:${PN}-ptest += " \
	python3-pyyaml \
"
