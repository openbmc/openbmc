SUMMARY = "Modules to make unittest and pytest look like Automake output, for ptest"
HOMEPAGE = "https://gitlab.com/rossburton/python-unittest-automake-output"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=f6f16008d9fb7349f06609329f1ab93b"

SRC_URI = "git://gitlab.com/rossburton/python-unittest-automake-output;protocol=https;branch=main;tag=${PV}"

SRCREV = "b04271fdc536fb0fdc8000769123dbddbd9a76cf"

inherit python_flit_core

RDEPENDS:${PN} += "python3-unittest"

BBCLASSEXTEND = "native nativesdk"
