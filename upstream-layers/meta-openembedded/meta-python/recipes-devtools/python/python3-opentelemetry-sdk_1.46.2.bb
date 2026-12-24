SUMMARY = "OpenTelemetry Python SDK"
DESCRIPTION = "Python SDK for OpenTelemetry, an open source \
observability framework for cloud native software."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=86d3f3a95c324c9479bd8986968f4327"

SRC_URI[sha256sum] = "b7d4f1089b9ffcd76a786c3531a9b781bfa546204828fb154d6b5900bf62c8da"

inherit pypi python_hatchling

RDEPENDS:${PN} += " \
    python3-opentelemetry-api \
    python3-opentelemetry-semantic-conventions \
    python3-typing-extensions \
"
