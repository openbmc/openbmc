SUMMARY = "Converting Can (Controller Area Network) Database Formats"
HOMEPAGE = "https://github.com/ebroecker/canmatrix"
LICENSE = "BSD-2-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=bb3bdbe015537f08812c87d93670ea1b"

SRC_URI[sha256sum] = "2df285180c716b574f036d9ea3a6efedea094abf6e155ffb6fc26c664edac738"

inherit pypi python_setuptools_build_meta

RDEPENDS:${PN} += "\
  python3-attrs \
  python3-click \
"
