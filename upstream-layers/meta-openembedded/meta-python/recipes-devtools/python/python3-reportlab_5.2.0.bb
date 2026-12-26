SUMMARY = "The Reportlab Toolkit."
DESCRIPTION = "An Open Source Python library for generating PDFs and graphics."

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=0221528264e2cc548ea1fa2f5062c879"

SRC_URI[sha256sum] = "4bb927fdabbff6ec52d4cdf53a2668388c5a9261e509797782772c9cd25a1da2"

CVE_PRODUCT = "reportlab"
CVE_STATUS[CVE-2020-28463] = "fixed-version: has been fixed since 3.5.55"
inherit pypi python_setuptools_build_meta

DEPENDS += "python3-wheel-native"

BBCLASSEXTEND = "native nativesdk"
