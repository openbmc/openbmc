require ttf.inc

SUMMARY = "Sazanami Gothic/Mincho Japanese TrueType fonts"
SUMMARY:ttf-sazanami-gothic = "Sazanami Gothic Japanese TrueType font"
SUMMARY:ttf-sazanami-mincho = "Sazanami Mincho Japanese TrueType font"
HOMEPAGE = "http://sourceforge.jp/projects/efont/"
LICENSE = "LicenseRef-PD"
LIC_FILES_CHKSUM = "file://README;md5=97d739900be6e852830f55aa3c07d4a0"

RPROVIDES:ttf-sazanami-gothic = "virtual-japanese-font"
RPROVIDES:ttf-sazanami-mincho = "virtual-japanese-font"

SRC_URI = "https://src.fedoraproject.org/repo/pkgs/sazanami-fonts/sazanami-${PV}.tar.bz2/b312f77829011547b19fc16956dc6f12/sazanami-${PV}.tar.bz2"
S = "${UNPACKDIR}/sazanami-${PV}"

PACKAGES = "ttf-sazanami-gothic ttf-sazanami-mincho"
FONT_PACKAGES = "ttf-sazanami-gothic ttf-sazanami-mincho"

FILES:ttf-sazanami-gothic = "${datadir}/fonts/truetype/sazanami-gothic.ttf \
                             ${datadir}/doc/ttf-sazanami-gothic/README"
FILES:ttf-sazanami-mincho = "${datadir}/fonts/truetype/sazanami-mincho.ttf \
                             ${datadir}/doc/ttf-sazanami-mincho/README"

do_install:append() {
    # README contains the redistribution license
    install -d ${D}${datadir}/doc/
    install -d ${D}${datadir}/doc/ttf-sazanami-gothic
    install -d ${D}${datadir}/doc/ttf-sazanami-mincho
    install -m 0644 ${S}/README ${D}${datadir}/doc/ttf-sazanami-gothic
    install -m 0644 ${S}/README ${D}${datadir}/doc/ttf-sazanami-mincho
}

SRC_URI[sha256sum] = "31d738456b2b2ffd5ebe6eb97623db179f54db25ade4bc168b92cd86ae75994c"
