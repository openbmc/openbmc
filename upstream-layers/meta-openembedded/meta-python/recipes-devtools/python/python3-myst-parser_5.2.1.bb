SUMMARY = "An extended commonmark compliant parser, with bridges to docutils/sphinx"
HOMEPAGE = "https://github.com/executablebooks/MyST-Parser"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=a38a1697260a7ad7bf29f44b362db1fc"

SRC_URI[sha256sum] = "abafc07e5ed7f78f1fe4d47281bbae5a0fcce28adeb5ba751203a0f38214fc09"

inherit pypi python_flit_core

RDEPENDS:${PN} = "\
    python3-docutils \
    python3-jinja2 \
    python3-markdown-it-py \
    python3-mdit-py-plugins \
    python3-pyyaml \
    python3-sphinx \
    "

BBCLASSEXTEND = "native nativesdk"
