SUMMARY = "Perl modules useful for manipulating date and time information"
DESCRIPTION = "This is the perl5 TimeDate distribution. It \
               requires perl version 5.003 or later."
HOMEPAGE = "https://metacpan.org/release/TimeDate"
BUGTRACKER = "https://github.com/cpan-authors/TimeDate/issues"
SECTION = "libs"
# You can redistribute it and/or modify it under the same terms as Perl itself.
LICENSE = "Artistic-1.0 OR GPL-1.0-or-later"
LIC_FILES_CHKSUM = "file://LICENSE;md5=785dacdd4fe95b580e7b020d087ce54e"

SRC_URI = "${CPAN_MIRROR}/authors/id/A/AT/ATOOMIC/TimeDate-${PV}.tar.gz"
SRC_URI[sha256sum] = "c896ea5f201836334cb426eb1dcc15c3285829f921add6c76795b8b8405eab1f"

S = "${UNPACKDIR}/TimeDate-${PV}"

inherit cpan ptest-perl

RDEPENDS:${PN} += "\
    perl-module-base \
    perl-module-carp \
    perl-module-exporter \
    perl-module-posix \
    perl-module-strict \
    perl-module-time-local \
    perl-module-utf8 \
"
RDEPENDS:${PN}-ptest += "\
    perl-module-extutils-makemaker \
    perl-module-extutils-mm-unix \
    perl-module-file-spec \
    perl-module-file-temp \
    perl-module-findbin \
    perl-module-test-more \
    perl-module-time-hires \
    perl-module-utf8 \
    perl-module-warnings \
    tzdata-americas \
    tzdata-asia \
    tzdata-core \
"

BBCLASSEXTEND = "native"
