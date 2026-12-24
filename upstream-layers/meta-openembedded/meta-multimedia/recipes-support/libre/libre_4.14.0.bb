SUMMARY = "Generic library for real-time communications with async I/O"
DESCRIPTION = "libre is a portable, generic library for real-time \
communications with async I/O support: SIP, SDP, RTP/RTCP, STUN/TURN/ICE, \
BFCP, HTTP and websockets, DNS and TLS. It is the base of baresip."
HOMEPAGE = "https://github.com/baresip/re"
BUGTRACKER = "https://github.com/baresip/re/issues"
SECTION = "libs/network"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=577f3759f01bb22ff222a93e90a20c6d"

SRC_URI = "git://github.com/baresip/re.git;protocol=https;branch=main;tag=v${PV}"
SRCREV = "7e18b65d09696a1b0418888d82be2e44e2917af6"

inherit cmake pkgconfig

EXTRA_OECMAKE = "-DLIBRE_BUILD_STATIC=${@ 'ON' if d.getVar('DISABLE_STATIC') == '' else 'OFF' }"

PACKAGECONFIG ??= "openssl zlib bfcp pcp rem rtmp sip unixsock"
PACKAGECONFIG[bfcp] = "-DUSE_BFCP=ON,-DUSE_BFCP=OFF"
# mbedtls is in meta-networking.
PACKAGECONFIG[mbedtls] = "-DUSE_MBEDTLS=ON,-DUSE_MBEDTLS=OFF,mbedtls"
PACKAGECONFIG[openssl] = "-DUSE_OPENSSL=ON,-DUSE_OPENSSL=OFF -DCMAKE_DISABLE_FIND_PACKAGE_OpenSSL=ON,openssl"
PACKAGECONFIG[pcp] = "-DUSE_PCP=ON,-DUSE_PCP=OFF"
PACKAGECONFIG[rem] = "-DUSE_REM=ON,-DUSE_REM=OFF"
PACKAGECONFIG[rtmp] = "-DUSE_RTMP=ON,-DUSE_RTMP=OFF"
PACKAGECONFIG[sip] = "-DUSE_SIP=ON,-DUSE_SIP=OFF"
PACKAGECONFIG[trace] = "-DUSE_TRACE=ON,-DUSE_TRACE=OFF"
PACKAGECONFIG[unixsock] = "-DUSE_UNIXSOCK=ON,-DUSE_UNIXSOCK=OFF"
PACKAGECONFIG[zlib] = ",-DCMAKE_DISABLE_FIND_PACKAGE_ZLIB=ON,zlib"

PACKAGECONFIG_CONFLICTS[mbedtls] = "openssl"
