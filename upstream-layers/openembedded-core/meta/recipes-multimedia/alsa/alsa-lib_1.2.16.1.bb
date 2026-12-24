SUMMARY = "ALSA sound library"
DESCRIPTION = "(Occasionally a.k.a. libasound) is a userspace library that \
provides a level of abstraction over the /dev interfaces provided by the kernel modules."
HOMEPAGE = "http://www.alsa-project.org"
BUGTRACKER = "http://alsa-project.org/main/index.php/Bug_Tracking"
SECTION = "libs/multimedia"
LICENSE = "GPL-2.0-or-later AND LGPL-2.1-only"
LIC_FILES_CHKSUM = "file://COPYING;md5=a916467b91076e631dd8edb7424769c7 \
                    file://src/socket.c;md5=285675b45e83f571c6a957fe4ab79c93;beginline=9;endline=24 \
                    "

SRC_URI = "https://www.alsa-project.org/files/pub/lib/${BP}.tar.bz2 \
           file://CVE-2026-90781.patch \
           file://CVE-2026-96674.patch \
           file://CVE-2026-96675.patch \
           file://run-ptest \
           "
SRC_URI[sha256sum] = "f740db7f488255944ffd4428416ee3390a96742856916433df468c281436480e"

inherit autotools pkgconfig ptest

EXTRA_OECONF += " \
    ${@bb.utils.contains('TARGET_FPU', 'soft', '--with-softfloat', '', d)} \
    --disable-python --disable-old-symbols \
"

PACKAGES =+ "alsa-server alsa-conf libatopology"

FILES:alsa-server = "${bindir}/*"
FILES:alsa-conf = "${datadir}/alsa/"
FILES:libatopology = "${libdir}/libatopology.so.*"

RDEPENDS:${PN}:class-target = "alsa-conf alsa-ucm-conf"
RDEPENDS:libatopology:class-target = "alsa-topology-conf"

# upgrade path
RPROVIDES:${PN} = "libasound"
RREPLACES:${PN} = "libasound"
RCONFLICTS:${PN} = "libasound"

RPROVIDES:${PN}-dev = "alsa-dev"
RREPLACES:${PN}-dev = "alsa-dev"
RCONFLICTS:${PN}-dev = "alsa-dev"

RPROVIDES:alsa-conf = "alsa-conf-base"
RREPLACES:alsa-conf = "alsa-conf-base"
RCONFLICTS:alsa-conf = "alsa-conf-base"

ALSA_LIB_PTEST_SKIP = "pcm pcm_min latency seq seq-ump-example playmidi1 \
                       timer rawmidi midiloop umpinfo oldapi queue_timer \
                       namehint chmap audio_time user-ctl-element-set \
                       pcm-multi-thread"

alsa_lib_ptest_progs() {
    for p in $(makefile-getvar ${B}/test/Makefile check_PROGRAMS); do
        case " ${ALSA_LIB_PTEST_SKIP} " in
        *" $p "*) continue ;;
        esac
        echo "$p"
    done
}

do_compile_ptest() {
    for p in $(alsa_lib_ptest_progs); do
        oe_runmake -C ${B}/test AM_CPPFLAGS="-I${S}/include" $p
    done
    for t in $(makefile-getvar ${B}/test/lsb/Makefile TESTS); do
        oe_runmake -C ${B}/test/lsb AM_CPPFLAGS="-I${S}/include" $t
    done
}

do_install_ptest() {
    names=""
    for p in $(alsa_lib_ptest_progs); do
        names="$names${names:+ }$p"
        ${B}/libtool --mode=install install -m 0755 ${B}/test/$p ${D}${PTEST_PATH}/$p
    done
    for t in $(makefile-getvar ${B}/test/lsb/Makefile TESTS); do
        names="$names${names:+ }$t"
        ${B}/libtool --mode=install install -m 0755 ${B}/test/lsb/$t ${D}${PTEST_PATH}/$t
    done

    sed -i -e "s#@TESTS@#$names#" ${D}${PTEST_PATH}/run-ptest
}

BBCLASSEXTEND = "native nativesdk"
