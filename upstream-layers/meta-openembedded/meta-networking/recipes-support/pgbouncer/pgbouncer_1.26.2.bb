SUMMARY = "Lightweight connection pooler for PostgreSQL"
HOMEPAGE = "https://www.pgbouncer.org/"
BUGTRACKER = "https://github.com/pgbouncer/pgbouncer/issues"
LICENSE = "BSD-1-Clause AND BSD-3-Clause AND ISC AND PostgreSQL"
LIC_FILES_CHKSUM = "file://COPYRIGHT;md5=d5f4369a96e12a98e8695033381d6c28 \
                    file://src/common/base64.c;beginline=6;endline=6;md5=e3aa2c2a657829cd2a61898e8fdde49b \
                    file://src/common/sha2.c;beginline=23;endline=48;md5=f924a973f231ccd44fa85d7938a71ece \
                    file://include/common/uthash.h;beginline=1;endline=21;md5=894975335149e863524c4d27839e8cfa \
                    "

SRC_URI = "https://www.pgbouncer.org/downloads/files/${PV}/${BP}.tar.gz \
           file://pgbouncer.init \
           file://pgbouncer.service \
           "
SRC_URI[sha256sum] = "bc3c7241160cda1648d34a89bea317b2a0be5db0a276b4232b4a880d603956d7"

UPSTREAM_CHECK_URI = "https://www.pgbouncer.org/downloads/"
UPSTREAM_CHECK_REGEX = "pgbouncer-(?P<pver>\d+(\.\d+)+)\.tar\.gz"

DEPENDS = "libevent"

inherit autotools-brokensep pkgconfig systemd update-rc.d useradd

CLEANBROKEN = True

EXTRA_AUTORECONF += "-I ${S}/lib/m4"

PACKAGECONFIG ??= "openssl cares ${@bb.utils.filter('DISTRO_FEATURES', 'pam systemd', d)}"
PACKAGECONFIG[openssl] = "--with-openssl --with-root-ca-file=${sysconfdir}/ssl/certs/ca-certificates.crt,--without-openssl,openssl,,ca-certificates"
PACKAGECONFIG[cares] = "--with-cares,--without-cares,c-ares"
PACKAGECONFIG[pam] = "--with-pam,--without-pam,libpam"
PACKAGECONFIG[ldap] = "--with-ldap,--without-ldap,openldap"
PACKAGECONFIG[systemd] = "--with-systemd,--without-systemd,systemd"

EXTRA_OEMAKE += "dist_man_MANS="

do_install:append() {
    install -d ${D}${sysconfdir}/pgbouncer
    install -m 0640 -g pgbouncer ${S}/etc/pgbouncer.ini ${D}${sysconfdir}/pgbouncer/
    install -m 0640 -g pgbouncer /dev/null ${D}${sysconfdir}/pgbouncer/userlist.txt
    install -D -m 0755 ${UNPACKDIR}/pgbouncer.init ${D}${sysconfdir}/init.d/pgbouncer
    install -D -m 0644 ${UNPACKDIR}/pgbouncer.service ${D}${systemd_system_unitdir}/pgbouncer.service
}

USERADD_PACKAGES = "${PN}"
USERADD_PARAM:${PN} = "--system --home-dir /nonexistent --no-create-home --shell /sbin/nologin --user-group pgbouncer"

INITSCRIPT_NAME = "pgbouncer"
INITSCRIPT_PARAMS = "start 65 . stop 35 0 1 2 3 4 5 6 ."

SYSTEMD_SERVICE:${PN} = "pgbouncer.service"
SYSTEMD_AUTO_ENABLE:${PN} = "disable"

CONFFILES:${PN} = "${sysconfdir}/pgbouncer/pgbouncer.ini \
                   ${sysconfdir}/pgbouncer/userlist.txt \
                   "
