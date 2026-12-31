SUMMARY = "Sphinx Theme reader"
HOMEPAGE = "https://github.com/readthedocs/sphinx_rtd_theme"
LICENSE = "MIT AND OFL-1.1"
LIC_FILES_CHKSUM = "file://LICENSE;md5=a1db7d4ef426c2935227264e1d4ae8f9 \
                    file://OFL-License.txt;md5=4534c22e0147eadb6828bd9fe86d4868 \
                    file://Apache-License-2.0.txt;md5=8a75796f0ef19c3f601d69857f5a9a5b"

RDEPENDS:${PN} += " \
    python3-compile \
    python3-sphinx \
    python3-sphinxcontrib-jquery \
"

SRC_URI[sha256sum] = "a075b2114163d74050edb00c8b693d8ef29090ec0c3766ae729283520c4eb777"

inherit setuptools3 pypi

#Fake out the setup scipt
export CI = "True"
export TOX_ENV_NAME = "True"

BBCLASSEXTEND = "native nativesdk"
