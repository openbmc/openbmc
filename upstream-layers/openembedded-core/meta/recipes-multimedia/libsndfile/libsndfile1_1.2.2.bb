SUMMARY = "Audio format Conversion library"
DESCRIPTION = "Library for reading and writing files containing sampled \
sound (such as MS Windows WAV and the Apple/SGI AIFF format) through \
one standard library interface."
HOMEPAGE = "https://libsndfile.github.io/libsndfile/"
DEPENDS = "flac libogg libvorbis"
SECTION = "libs/multimedia"
LICENSE = "LGPL-2.1-only"

SRC_URI = "${GITHUB_BASE_URI}/download/${PV}/libsndfile-${PV}.tar.xz \
           file://noopus.patch \
           file://CVE-2022-33065-01.patch \
           file://CVE-2022-33065-02.patch \
           file://CVE-2022-33065-03.patch \
           file://CVE-2022-33065-04.patch \
           file://CVE-2022-33065-05.patch \
           file://CVE-2022-33065-06.patch \
           file://CVE-2022-33065-07.patch \
           file://CVE-2022-33065-08.patch \
           file://CVE-2022-33065-09.patch \
           file://CVE-2022-33065-10.patch \
           file://CVE-2022-33065-11.patch \
           file://CVE-2022-33065-12.patch \
           file://CVE-2022-33065-13.patch \
           file://CVE-2024-50612.patch \
           file://0001-Include-stdbool.h-instead-of-redefining-bool-true-an.patch \
           file://CVE-2025-56226-01.patch \
           file://CVE-2025-56226-02.patch \
           file://0001-sds-avoid-divide-by-zero-in-sds_byterate-for-zero-fr.patch \
           file://CVE-2026-37555.patch \
           file://CVE-2024-50613.patch \
           file://CVE-2025-52194.patch \
           file://CVE-2026-109828-01.patch \
           file://CVE-2026-109828-02.patch \
          "
GITHUB_BASE_URI = "https://github.com/libsndfile/libsndfile/releases/"

SRC_URI[sha256sum] = "3799ca9924d3125038880367bf1468e53a1b7e3686a934f098b7e1d286cdb80e"

LIC_FILES_CHKSUM = "file://COPYING;md5=e77fe93202736b47c07035910f47974a"

CVE_PRODUCT = "libsndfile"
CVE_STATUS[CVE-2022-33064] = "disputed: UBSan false positive, cue accesses stay within the psf_cues_alloc() allocation, see https://github.com/libsndfile/libsndfile/issues/832"

S = "${UNPACKDIR}/libsndfile-${PV}"

PACKAGECONFIG ??= "${@bb.utils.filter('DISTRO_FEATURES', 'alsa', d)}"
PACKAGECONFIG[alsa] = "--enable-alsa,--disable-alsa,alsa-lib"
PACKAGECONFIG[regtest] = "--enable-sqlite,--disable-sqlite,sqlite3"

inherit autotools lib_package pkgconfig multilib_header github-releases

do_install:append() {
    oe_multilib_header sndfile.h
}
