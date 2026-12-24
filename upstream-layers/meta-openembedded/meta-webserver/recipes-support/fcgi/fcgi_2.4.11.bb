DESCRIPTION = "FastCGI is a protocol for interfacing interactive programs with a web server."
HOMEPAGE = "http://www.fastcgi.com"
LICENSE = "OML"
LIC_FILES_CHKSUM = "file://LICENSE.md;md5=e3aacac3a647af6e7e31f181cda0a06a"

SRCREV = "a4cf5424e9b27e61050f87a7871774ae6f115c1a"

SRC_URI = "git://github.com/FastCGI-Archives/fcgi2.git;protocol=https;branch=master;tag=${PV} \
          "

UPSTREAM_CHECK_GITTAGREGEX = "^(?P<pver>\d+(\.\d+)+)$"

inherit autotools

PARALLEL_MAKE = ""
