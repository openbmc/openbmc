SUMMARY = "Snowball compiler and stemming algorithms"
HOMEPAGE = "https://github.com/snowballstem/snowball"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://COPYING;md5=07c3b61d971c3df6e19ce439cfe1fb8c"

SRC_URI[sha256sum] = "9fb598dd17dafe7b3679605b40aa54452dc5fad2fb67c860fffef05f67867fe7"

inherit pypi python_setuptools_build_meta

BBCLASSEXTEND = "native nativesdk"
