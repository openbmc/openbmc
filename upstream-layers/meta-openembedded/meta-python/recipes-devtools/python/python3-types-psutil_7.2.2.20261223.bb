SUMMARY = "Typing stubs for psutil"
HOMEPAGE = "https://github.com/python/typeshed"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=ec038232ab86edd7354b091c54e190e2"

inherit pypi python_setuptools_build_meta

SRC_URI[sha256sum] = "c6b3dedeaf7ec401db8cf2a2965f5dd2e295dd205fd931f3448263af453cac8b"

BBCLASSEXTEND = "native"

RDEPENDS:${PN} += "\
	python3-psutil \
"
