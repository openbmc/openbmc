SUMMARY = "OpenTelemetry Python API"
DESCRIPTION = "Python API for OpenTelemetry, an open source \
observability framework for cloud native software."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=86d3f3a95c324c9479bd8986968f4327"

SRC_URI[sha256sum] = "8d740299afccbd592fce4e3b37cb48f5f4719ed1ace5415b6e5db9654725ad16"

inherit pypi python_hatchling

RDEPENDS:${PN} += "python3-typing-extensions"
