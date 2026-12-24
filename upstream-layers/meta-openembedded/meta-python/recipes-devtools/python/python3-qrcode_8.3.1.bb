SUMMARY = "QR Code image generator"
SECTION = "devel/python"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=4b802d2a65df4626623c79757f486af9"

SRC_URI[sha256sum] = "1cfeaea9b4412af65ed8a9975473e892d00e6e2fee81fa1ba2d4c6e75a103760"

inherit pypi python_poetry_core

PACKAGECONFIG ?= "pillow png"
PACKAGECONFIG[pillow] = ",,,python3-pillow"
PACKAGECONFIG[png] = ",,,python3-pypng"

RDEPENDS:${PN} = " \
    python3-typing-extensions \
"
