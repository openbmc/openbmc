SUMMARY = "IPv4 and IPv6 address and range types for PostgreSQL"
DESCRIPTION = "ip4r adds the data types ip4, ip4r, ip6, ip6r, ipaddress \
and iprange to PostgreSQL for single addresses and address ranges, with \
GiST index support for containment and overlap searches."
HOMEPAGE = "https://github.com/RhodiumToad/ip4r"
BUGTRACKER = "https://github.com/RhodiumToad/ip4r/issues"
LICENSE = "PostgreSQL"
LIC_FILES_CHKSUM = "file://LICENSE;md5=8ddb8314ff6553bc394f4a394c3bb935"

SRC_URI = "git://github.com/RhodiumToad/ip4r.git;protocol=https;branch=master;tag=${PV}"
SRCREV = "261341b1a4119226d22c2758f38bf63ac9e3a446"

inherit ptest-pgxs
