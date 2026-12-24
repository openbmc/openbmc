SUMMARY = "Linux LED class control library and CLI utility"
DESCRIPTION = "Provides libsysled for discovering and controlling Linux /sys/class/leds devices (solo, multicolor/RGB, and pattern triggers) along with the sysledctl command-line utility."
HOMEPAGE = "https://github.com/PREMjITHT/sysledctl"
BUGTRACKER = "https://github.com/PREMjITHT/sysledctl/issues"
SECTION = "console/utils"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=2c6a0eadc3cb26eec5e1a9c930b7db12"

SRC_URI = "git://github.com/PREMjITHT/sysledctl.git;protocol=https;branch=release/0.1;tag=v${PV}"
SRCREV = "e398847a77dc9de66c05c644b230fc30fd2966cf"
UPSTREAM_CHECK_GITTAGREGEX = "v(?P<pver>\d+(\.\d+)+)"

inherit meson pkgconfig

PACKAGECONFIG ??= "cli"
PACKAGECONFIG[cli] = "-Dbuild_cli=true,-Dbuild_cli=false"
PACKAGECONFIG[tests] = "-Dbuild_tests=true,-Dbuild_tests=false"

PACKAGES =+ "libsysled"
FILES:libsysled = "${libdir}/libsysled.so.*"

BBCLASSEXTEND = "native nativesdk"
