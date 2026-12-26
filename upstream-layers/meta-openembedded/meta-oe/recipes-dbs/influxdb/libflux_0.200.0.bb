SUMMARY = "Flux data scripting language core library"
DESCRIPTION = "libflux is the Rust part of the Flux language: the parser, \
semantic analysis and the compiled standard library. InfluxDB 1.x links it \
in statically through cgo."
HOMEPAGE = "https://github.com/influxdata/flux"
SECTION = "libs"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=f39a8d10930fb37bd59adabb3b9d0bd6"

SRC_URI = "git://github.com/influxdata/flux.git;protocol=https;branch=master;tag=v${PV}"
SRCREV = "b03b6bce7c27b8accc0cd00b12e32439a8fe19c3"

# influxdb links libflux through the flux Go module (v0.200.0 in influxdb-go-mods.inc);
# the two versions have to move together
RECIPE_NO_UPDATE_REASON = "Must match the github.com/influxdata/flux version used by influxdb"

require ${BPN}-crates.inc

inherit cargo cargo-update-recipe-crates

CARGO_SRC_DIR = "libflux"
CARGO_LOCK_SRC_DIR = "${S}/libflux"
CARGO_BUILD_FLAGS:append = " -p flux --lib"

do_install() {
    install -d ${D}${libdir}/pkgconfig ${D}${includedir}/influxdata
    install -m 0644 ${B}/target/${CARGO_TARGET_SUBDIR}/libflux.a ${D}${libdir}/
    install -m 0644 ${S}/libflux/include/influxdata/flux.h ${D}${includedir}/influxdata/
    cat > ${D}${libdir}/pkgconfig/flux.pc <<EOF
prefix=${prefix}
libdir=${libdir}
includedir=${includedir}

Name: Flux
Version: ${PV}
Description: Library for the InfluxData Flux engine
Libs: -L${libdir} -lflux -ldl -lpthread -lm
Cflags: -I${includedir}
EOF
}

# Only a static library is installed; the main package would be empty.
ALLOW_EMPTY:${PN} = True
