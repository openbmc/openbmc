require sqlite3.inc

LICENSE = "blessing"
LIC_FILES_CHKSUM = "file://sqlite3.h;endline=11;md5=786d3dc581eff03f4fd9e4a77ed00c66"

SRC_URI = "http://www.sqlite.org/2026/sqlite-autoconf-${SQLITE_PV}.tar.gz"
SRC_URI[sha256sum] = "81f5be397049b0cae1b167f2225af7646fc0f82e4a9b3c48c9ea3a533e21d77a"

SRC_URI += "\
	file://0001-Add-option-to-disable-zlib.patch \
	file://CVE-2026-11822_CVE-2026-11824.patch \
	file://CVE-2026-119377-dependent_p1.patch \
	file://CVE-2026-119377-dependent_p2.patch \
	file://CVE-2026-119377_p1.patch \
	file://CVE-2026-119377_p2.patch \
	file://CVE-2026-119373.patch \
	file://CVE-2026-119374.patch \
	file://CVE-2026-119375.patch \
	file://CVE-2026-119379.patch \
	file://CVE-2026-119372.patch \
	file://CVE-2026-119378.patch \
	file://CVE-2026-119376.patch \
	file://CVE-2026-119371-dependent.patch \
	file://CVE-2026-119371.patch \
	file://CVE-2026-119591.patch \
"
