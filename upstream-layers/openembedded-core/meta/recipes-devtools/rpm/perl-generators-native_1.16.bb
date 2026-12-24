SUMMARY = "RPM Perl dependency generators"
DESCRIPTION = "perl.prov and perl.req scripts, and rpm fileattrs, which \
generate perl(Module::Name) Provides and Requires for Perl modules and \
scripts. These were part of rpm until 4.20 and are now maintained \
separately by Fedora."
HOMEPAGE = "https://github.com/jplesnik/generators"
SECTION = "devel"
LICENSE = "GPL-1.0-or-later"
LIC_FILES_CHKSUM = "file://template/bin/perl.req;beginline=3;endline=5;md5=7e481c192a18a8dbf8ed22f568489e1e"

SRC_URI = "https://jplesnik.fedorapeople.org/generators/generators-${PV}.tar.gz \
           file://0001-perl.req-make-Fedora-VSP-optional.patch \
           file://0002-perl.req-optionally-report-indented-require.patch \
           "
SRC_URI[sha256sum] = "36cf8c16ec969826217ff7458535a29714cb471dadba1672a303034d029a6e64"

S = "${UNPACKDIR}/generators-${PV}"

inherit native

# Scripts only, run with the host perl (HOSTTOOLS)
do_configure[noexec] = True
do_compile[noexec] = True

do_install() {
    install -d ${D}${libdir}/rpm/fileattrs
    for f in perl.prov perl.req; do
        sed -e 's/__PERL_NS__/perl/' -e 's/__PERL_SUFFIX__//' \
            -e '1s|^#!/usr/bin/perl|#!/usr/bin/env perl|' \
            ${S}/template/bin/$f > ${D}${libdir}/rpm/$f
        chmod 0755 ${D}${libdir}/rpm/$f
    done

    # Provides only: generated Requires include optional dependencies, which
    # would become hard rpm Requires via FILERDEPENDS
    sed -e 's/__PERL_SUFFIX__//' -e '/__perllib_requires/d' \
        ${S}/template/fileattrs/perllib.attr > ${D}${libdir}/rpm/fileattrs/perllib.attr
}
