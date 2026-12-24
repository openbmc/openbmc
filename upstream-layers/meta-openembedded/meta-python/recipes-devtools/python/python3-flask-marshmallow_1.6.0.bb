SUMMARY = "Flask + marshmallow for beautiful APIs"
HOMEPAGE = "https://github.com/marshmallow-code/flask-marshmallow"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=27586b20700d7544c06933afe56f7df4"

inherit pypi python_flit_core

SRC_URI[sha256sum] = "2e72529c6a7fea2d3500df99ab85a28432a2d713c278989d59e52c2da2228db9"

RDEPENDS:${PN} += "\
    python3-flask \
    python3-marshmallow \
    "
