require ttf.inc

SUMMARY = "MPlus font - TTF Edition"
HOMEPAGE = "https://mplusfonts.github.io/"
LICENSE = "OFL-1.1"
LIC_FILES_CHKSUM = "file://OFL.txt;md5=ee870a4a7cee012360178b2f8bccb725"

SRC_URI = "git://github.com/coz-m/MPLUS_FONTS.git;protocol=https;branch=master"
SRCREV = "30f3f37e5291142fc55e94e7a9597237c118f0f0"

# Upstream publishes no tags or GitHub releases, so track new commits instead.
UPSTREAM_CHECK_COMMITS = True

PACKAGESPLITFUNCS:prepend = "split_ttf_mplus_packages "

python split_ttf_mplus_packages() {
    plugindir = d.expand('${datadir}/fonts/ttf-mplus/')
    packages = do_split_packages(d, plugindir, r'^(.*)\.ttf$', 'ttf-%s', 'TTF Font %s')
    d.setVar('FONT_PACKAGES', ' '.join(packages))
}

do_install() {
    install -d ${D}${datadir}/fonts/ttf-mplus
    for f in fonts/*/ttf/*.ttf fonts/*/variable/*.ttf; do
        install -m 0644 $f ${D}${datadir}/fonts/ttf-mplus/"$(basename "$f" | tr '[]' '_')"
    done
}
