SUMMARY = "PulseAudio client libraries"
DESCRIPTION = "The PulseAudio client libraries (libpulse, libpulse-simple and \
libpulse-mainloop-glib) and command line tools, built without the sound \
server. Applications using them talk to PipeWire through pipewire-pulse."
HOMEPAGE = "https://www.freedesktop.org/wiki/Software/PulseAudio/"
BUGTRACKER = "https://gitlab.freedesktop.org/pulseaudio/pulseaudio/-/issues"
SECTION = "libs/multimedia"

# The client libraries are LGPL-2.1-or-later; BSD-3-Clause and MIT code is
# shared with the server in src/pulsecore.
LICENSE = "LGPL-2.1-or-later AND BSD-3-Clause AND MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=0e5cd938de1a7a53ea5adac38cc10c39 \
                    file://LGPL;md5=2d5025d4aa3495befef8f17206a5b0a1 \
                    file://src/pulsecore/filter/LICENSE.WEBKIT;md5=49defbaffddf8c51faf606ff7fc3b1f7 \
                    file://src/pulsecore/rtkit.h;beginline=6;endline=29;md5=3f00ff966716ae0817c31576d1473528 \
                    "

SRC_URI = "https://www.freedesktop.org/software/pulseaudio/releases/pulseaudio-${PV}.tar.xz"
SRC_URI[sha256sum] = "053794d6671a3e397d849e478a80b82a63cb9d8ca296bd35b73317bb5ceb87b5"

UPSTREAM_CHECK_URI = "https://www.freedesktop.org/software/pulseaudio/releases/"
UPSTREAM_CHECK_REGEX = "pulseaudio-(?P<pver>\d+(\.(?!99)\d+)+)\.tar"

S = "${UNPACKDIR}/pulseaudio-${PV}"

DEPENDS = "glib-2.0 libsndfile1 m4-native"

inherit meson pkgconfig gettext bash-completion

# The glib mainloop symbols in the version script are only defined in
# libpulse-mainloop-glib, so lld's default --no-undefined-version fails.
LDFLAGS += "${@bb.utils.contains('DISTRO_FEATURES', 'ld-is-lld', ' -Wl,--undefined-version', '', d)}"

EXTRA_OEMESON = " \
    -Ddaemon=false \
    -Dclient=true \
    -Ddoxygen=false \
    -Dman=false \
    -Dtests=false \
    -Ddatabase=simple \
    -Dglib=enabled \
    -Dgsettings=disabled \
    -Dgtk=disabled \
    -Dorc=disabled \
    -Dopenssl=disabled \
    -Dvalgrind=disabled \
    -Dzshcompletiondir=no \
    -Drunning-from-build-tree=false \
"

PACKAGECONFIG ??= "dbus ${@bb.utils.filter('DISTRO_FEATURES', 'ipv6 x11', d)}"
PACKAGECONFIG[dbus] = "-Ddbus=enabled,-Ddbus=disabled,dbus"
PACKAGECONFIG[ipv6] = "-Dipv6=true,-Dipv6=false"
PACKAGECONFIG[x11] = "-Dx11=enabled,-Dx11=disabled,virtual/libx11 libxtst libice libsm libxcb"
# The OSS wrapper (padsp) does not build with 64-bit time_t on 32-bit targets.
PACKAGECONFIG[oss-output] = "-Doss-output=enabled,-Doss-output=disabled"

PACKAGE_BEFORE_PN += "${PN}-simple ${PN}-mainloop-glib ${PN}-utils"

FILES:${PN}-simple = "${libdir}/libpulse-simple${SOLIBS}"
FILES:${PN}-mainloop-glib = "${libdir}/libpulse-mainloop-glib${SOLIBS}"
FILES:${PN}-utils = "${bindir} ${libdir}/pulseaudio/libpulsedsp.so"
FILES:${PN} += "${libdir}/pulseaudio/libpulsecommon-*.so"
FILES:${PN}-dev += "${libdir}/cmake ${datadir}/vala"

# pa-info is a bash script
RDEPENDS:${PN}-utils = "bash"

CONFFILES:${PN} = "${sysconfdir}/pulse/client.conf"
