SUMMARY = "Perl module to decode/encode json files"
DESCRIPTION = "This package contains the JSON.pm module with friends. \
The module implements JSON encode/decode."

HOMEPAGE = "https://metacpan.org/pod/JSON"
SECTION = "libs"
LICENSE = "Artistic-1.0 OR GPL-1.0-or-later"
LIC_FILES_CHKSUM = "file://README;beginline=1171;endline=1176;md5=3be2cb8159d094768e67386c453e8bbe"

DEPENDS += "perl"

SRC_URI = "git://github.com/makamaka/JSON.git;protocol=https;branch=master"

SRCREV = "9702cdf5b605e828bebddc0679646241917587a5"
# PV follows the plain upstream tags (4.11); PE covers the move away from the
# zero-padded CPAN form (4.05000), which sorted above newer releases
PE = "1"
UPSTREAM_CHECK_GITTAGREGEX = "^(?P<pver>\d+\.\d+)$"


inherit cpan

RDEPENDS:${PN} += "perl"

BBCLASSEXTEND = "native nativesdk"
