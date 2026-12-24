SUMMARY = "OpenTelemetry Semantic Conventions"
DESCRIPTION = "Semantic conventions for OpenTelemetry, an open source \
observability framework for cloud native software."

LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=86d3f3a95c324c9479bd8986968f4327"

SRC_URI[sha256sum] = "cdde2abfd9599c97a4bcf297a1554806e5b006f86e5213897ec6c14505bc4f90"

inherit pypi python_hatchling

UPSTREAM_CHECK_REGEX = "(?i)opentelemetry[_-]semantic[_-]conventions-(?P<pver>\d+(\.\d+)+b\d+)\.tar\.gz"

RDEPENDS:${PN} += " \
    python3-opentelemetry-api \
    python3-typing-extensions \
"
