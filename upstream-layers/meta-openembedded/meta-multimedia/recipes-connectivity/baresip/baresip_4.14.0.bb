SUMMARY = "Modular SIP user agent with audio and video support"
DESCRIPTION = "baresip is a portable and modular SIP user agent with audio \
and video support. Codecs, audio and video drivers, user interfaces and \
media processing are loadable modules."
HOMEPAGE = "https://github.com/baresip/baresip"
BUGTRACKER = "https://github.com/baresip/baresip/issues"
SECTION = "net"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=5c9d769bd5f2f792b52518bcf6961f69"

SRC_URI = "git://github.com/baresip/baresip.git;protocol=https;branch=main;tag=v${PV}"
SRCREV = "96a5de241db5f6a57fab30e8b73f9f54bdf9be53"

DEPENDS = "libre"

inherit cmake pkgconfig

# Each module that needs a library builds only when its option is on: the
# option either requires the module's find_package() or disables it, so
# nothing is built because its library happens to be in the sysroot. The
# modules with no dependency beyond libre are always built.
PACKAGECONFIG ??= "${@bb.utils.filter('DISTRO_FEATURES', 'alsa pipewire pulseaudio', d)} \
    openssl opus"

PACKAGECONFIG[aac] = "-DCMAKE_REQUIRE_FIND_PACKAGE_AAC=ON,-DCMAKE_DISABLE_FIND_PACKAGE_AAC=ON,fdk-aac"
PACKAGECONFIG[alsa] = "-DCMAKE_REQUIRE_FIND_PACKAGE_ALSA=ON,-DCMAKE_DISABLE_FIND_PACKAGE_ALSA=ON,alsa-lib"
PACKAGECONFIG[amr] = "-DCMAKE_REQUIRE_FIND_PACKAGE_AMR=ON,-DCMAKE_DISABLE_FIND_PACKAGE_AMR=ON,opencore-amr vo-amrwbenc"
PACKAGECONFIG[av1] = "-DCMAKE_REQUIRE_FIND_PACKAGE_AOM=ON,-DCMAKE_DISABLE_FIND_PACKAGE_AOM=ON,aom"
PACKAGECONFIG[ctrl-dbus] = "-DCMAKE_REQUIRE_FIND_PACKAGE_GIO=ON,-DCMAKE_DISABLE_FIND_PACKAGE_GIO=ON,glib-2.0 glib-2.0-native"
PACKAGECONFIG[ffmpeg] = "-DCMAKE_REQUIRE_FIND_PACKAGE_FFMPEG=ON,-DCMAKE_DISABLE_FIND_PACKAGE_FFMPEG=ON,ffmpeg"
PACKAGECONFIG[gst] = "-DCMAKE_REQUIRE_FIND_PACKAGE_GST=ON,-DCMAKE_DISABLE_FIND_PACKAGE_GST=ON,gstreamer1.0"
PACKAGECONFIG[gtk] = "-DCMAKE_REQUIRE_FIND_PACKAGE_GTK3=ON,-DCMAKE_DISABLE_FIND_PACKAGE_GTK3=ON,gtk+3"
PACKAGECONFIG[jack] = "-DCMAKE_REQUIRE_FIND_PACKAGE_JACK=ON,-DCMAKE_DISABLE_FIND_PACKAGE_JACK=ON,jack"
# mosquitto is in meta-networking.
PACKAGECONFIG[mqtt] = "-DCMAKE_REQUIRE_FIND_PACKAGE_MOSQUITTO=ON,-DCMAKE_DISABLE_FIND_PACKAGE_MOSQUITTO=ON,mosquitto"
PACKAGECONFIG[openssl] = "-DUSE_OPENSSL=ON -DCMAKE_REQUIRE_FIND_PACKAGE_OpenSSL=ON,-DUSE_OPENSSL=OFF -DCMAKE_DISABLE_FIND_PACKAGE_OpenSSL=ON,openssl"
PACKAGECONFIG[opus] = "-DCMAKE_REQUIRE_FIND_PACKAGE_OPUS=ON,-DCMAKE_DISABLE_FIND_PACKAGE_OPUS=ON,libopus"
PACKAGECONFIG[pipewire] = "-DCMAKE_REQUIRE_FIND_PACKAGE_PIPEWIRE=ON,-DCMAKE_DISABLE_FIND_PACKAGE_PIPEWIRE=ON,pipewire"
PACKAGECONFIG[portaudio] = "-DCMAKE_REQUIRE_FIND_PACKAGE_PORTAUDIO=ON,-DCMAKE_DISABLE_FIND_PACKAGE_PORTAUDIO=ON,portaudio-v19"
PACKAGECONFIG[pulseaudio] = "-DCMAKE_REQUIRE_FIND_PACKAGE_PULSE=ON,-DCMAKE_DISABLE_FIND_PACKAGE_PULSE=ON,libpulse"
PACKAGECONFIG[sdl] = "-DCMAKE_REQUIRE_FIND_PACKAGE_SDL=ON,-DCMAKE_DISABLE_FIND_PACKAGE_SDL=ON,libsdl2"
PACKAGECONFIG[snapshot] = "-DCMAKE_REQUIRE_FIND_PACKAGE_PNG=ON,-DCMAKE_DISABLE_FIND_PACKAGE_PNG=ON,libpng"
PACKAGECONFIG[sndfile] = "-DCMAKE_REQUIRE_FIND_PACKAGE_SNDFILE=ON,-DCMAKE_DISABLE_FIND_PACKAGE_SNDFILE=ON,libsndfile1"
PACKAGECONFIG[spandsp] = "-DCMAKE_REQUIRE_FIND_PACKAGE_SPANDSP=ON,-DCMAKE_DISABLE_FIND_PACKAGE_SPANDSP=ON,spandsp"
PACKAGECONFIG[v4l2] = "-DCMAKE_REQUIRE_FIND_PACKAGE_V4L2=ON,-DCMAKE_DISABLE_FIND_PACKAGE_V4L2=ON,v4l-utils"
PACKAGECONFIG[vpx] = "-DCMAKE_REQUIRE_FIND_PACKAGE_VPX=ON,-DCMAKE_DISABLE_FIND_PACKAGE_VPX=ON,libvpx"
PACKAGECONFIG[webrtc-aec] = "-DCMAKE_REQUIRE_FIND_PACKAGE_WEBRTC_AEC=ON,-DCMAKE_DISABLE_FIND_PACKAGE_WEBRTC_AEC=ON,webrtc-audio-processing-1"
PACKAGECONFIG[x11] = "-DCMAKE_REQUIRE_FIND_PACKAGE_X11=ON,-DCMAKE_DISABLE_FIND_PACKAGE_X11=ON,libx11 libxext"

# The aptx, codec2, g7221, gzrtp and libg722 modules' libraries have no
# recipe. baresip uses no zlib itself: that lookup is libre's CMake config.
EXTRA_OECMAKE = "-DCMAKE_DISABLE_FIND_PACKAGE_APTX=ON \
    -DCMAKE_DISABLE_FIND_PACKAGE_CODEC2=ON \
    -DCMAKE_DISABLE_FIND_PACKAGE_G7221=ON \
    -DCMAKE_DISABLE_FIND_PACKAGE_GZRTP=ON \
    -DCMAKE_DISABLE_FIND_PACKAGE_LIBG722=ON \
    -DCMAKE_DISABLE_FIND_PACKAGE_ZLIB=ON \
    -DDEFAULT_CAFILE=${sysconfdir}/ssl/certs/ca-certificates.crt"

PACKAGES_DYNAMIC = "^${PN}-module-.*"

python populate_packages:prepend () {
    moddir = d.expand('${libdir}/baresip/modules')
    modules = do_split_packages(d, moddir, r'^(.*)\.so$', '${PN}-module-%s',
                                'baresip %s module', prepend=True)
    d.appendVar('RRECOMMENDS:' + d.getVar('PN'), ' ' + ' '.join(sorted(modules)))
}
