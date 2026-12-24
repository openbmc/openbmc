require ttf.inc

SUMMARY = "Google noto emoji font pack"
HOMEPAGE = "https://github.com/googlefonts/noto-emoji"
LICENSE = "OFL-1.1"
LIC_FILES_CHKSUM = "file://2D/fonts/LICENSE;md5=55719faa0112708e946b820b24b14097"

SRC_URI = "git://github.com/googlefonts/noto-emoji;branch=main;protocol=https;lfs=0;tag=v2026-09-24-unicode18_0"
SRCREV = "e20cbc2bbec1926686be9f9bee7d1d2cfa1fea0e"
PE = "1"

# Releases are tagged by date (vYYYY-MM-DD-unicodeNN_N) without the font version
UPSTREAM_VERSION_UNKNOWN = True
UPSTREAM_CHECK_GITTAGREGEX = "^v(?P<pver>\d{4}-\d{2}-\d{2})-unicode"

PACKAGES =+ "${PN}-color ${PN}-color-noflags ${PN}-colrv1 ${PN}-colrv1-noflags"
FONT_PACKAGES = "${PN} ${PN}-color ${PN}-color-noflags ${PN}-colrv1 ${PN}-colrv1-noflags"

FILES:${PN} = "${datadir}/fonts/truetype/*.ttf"
FILES:${PN}-color = "${datadir}/fonts/truetype/NotoColorEmoji.ttf"
FILES:${PN}-color-noflags = "${datadir}/fonts/truetype/NotoColorEmoji-noflags.ttf"
# The COLRv1 format is a color scalable font compared with the previous color bitmap fonts.
# COLRv1 is significantly smaller than the color bitmap format (~5MB vs ~11MB).
FILES:${PN}-colrv1 = "${datadir}/fonts/truetype/Noto-COLRv1.ttf"
FILES:${PN}-colrv1-noflags = "${datadir}/fonts/truetype/Noto-COLRv1-noflags.ttf"

do_compile[noexec] = True

# Only the 2D fonts; 3D/fonts holds Git LFS pointers
do_install() {
    install -d ${D}${datadir}/fonts/truetype/
    install -m 0644 ${S}/2D/fonts/*.ttf ${D}${datadir}/fonts/truetype/
}
