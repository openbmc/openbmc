SUMMARY = "Typing stubs for setuptools"
HOMEPAGE = "https://github.com/python/typeshed"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://PKG-INFO;beginline=6;endline=6;md5=320eb2c24b8d2e890b6800000ce9352c"

inherit pypi python_setuptools_build_meta


SRC_URI[sha256sum] = "3965c19fe0184d73df7f3b1852e284491233b9b091ee036f0c26b80544c51762"

BBCLASSEXTEND = "native"
