DESCRIPTION = "Linux Serial Test Application"
HOMEPAGE = "https://github.com/cbrake/linux-serial-test"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSES/MIT;md5=544799d0b492f119fa04641d1b8868ed"

SRC_URI = "git://github.com/cbrake/linux-serial-test.git;protocol=https;branch=master"
PV = "0+git"
SRCREV = "6a28493a29f7b941172bc58cf4fdabbf8109022f"

# Upstream repo does not tag
UPSTREAM_CHECK_COMMITS = True


inherit cmake
