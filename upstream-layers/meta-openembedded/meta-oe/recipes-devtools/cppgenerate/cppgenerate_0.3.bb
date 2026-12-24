SUMMARY = "C++ Code Generator library"
BUGTRACKER = "https://github.com/rm5248/libcppgenerate/issues"
SECTION = "libs"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=fa818a259cbed7ce8bc2a22d35a464fc"

SRC_URI = "git://github.com/rm5248/libcppgenerate.git;branch=master;protocol=https"

SRCREV = "c45f1c0231446f7634a6c521461a6585fa9959fe"

# Upstream stopped tagging after cppgenerate-0.2; PV 0.3 comes from the version
# in master's CMakeLists.txt, so tags can only ever look like a downgrade.
UPSTREAM_CHECK_COMMITS = True

inherit cmake

BBCLASSEXTEND = "native nativesdk"
