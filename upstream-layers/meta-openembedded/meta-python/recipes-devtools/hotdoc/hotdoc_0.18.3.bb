SUMMARY = "Hotdoc is a documentation framework"
DESCRIPTION = "Hotdoc is a documentation micro-framework. It provides an interface for extensions to plug upon, along with some base objects (formatters, ...)"
HOMEPAGE = "https://github.com/hotdoc/hotdoc"

# The default theme bundles these JavaScript libraries and fonts
THEME_NPM = "${S}/hotdoc/hotdoc_bootstrap_theme/node_modules"

LICENSE = "LGPL-2.1-or-later AND MIT AND (GPL-2.0-only OR MIT)"
LIC_FILES_CHKSUM = "file://COPYING;md5=90263a49bc1d9a204656fec4d5616c66 \
                    file://${THEME_NPM}/anchor-js/anchor.js;beginline=1;endline=5;md5=50c1b2cde48b467258801814ab02c0fa \
                    file://${THEME_NPM}/bootstrap/LICENSE;md5=daaa3d40b9f79d0c80027c05116c083c \
                    file://${THEME_NPM}/bootstrap-toc/LICENSE.md;md5=d4aca557b9ca213572c14d68f962834c \
                    file://${THEME_NPM}/compare-versions/LICENSE;md5=0e2a8ffba75c439b2928fa0fe67769fb \
                    file://${THEME_NPM}/jquery/LICENSE.txt;md5=de877aa6d744cc160ff41c26a8e4811f \
                    file://${THEME_NPM}/jquery-touchswipe/LICENSE;md5=820eac125a44877b46a01496ec5716f2 \
                    file://${THEME_NPM}/malihu-custom-scrollbar-plugin/jquery.mCustomScrollbar.js;beginline=10;endline=30;md5=b8beb47a18c213930a1ad9d587ada2a2 \
                    file://${THEME_NPM}/mustache/LICENSE;md5=33fa3c7f27611cfb1191e5aa2bb107b1 \
                    file://${THEME_NPM}/typeahead.js/LICENSE;md5=3c1e620fdfdc32344835b6b04915dab1 \
                    "

SRC_URI[sha256sum] = "cf22977cae68ca2f1e223dc901258dcbbd0e07eca924d8156c4fc94a54cad40b"

SRC_URI += "file://0001-c_comment_scanner-Run-flex-with-noline.patch \
            file://0002-css-track-lessc-dependencies-via-depfile-instead-of-depend_files.patch;patchdir=hotdoc/hotdoc_bootstrap_theme \
            "

# The theme's "npm install" is replaced by these, at the versions npm resolves
# for its package.json; lessc only builds the CSS and is not installed.
NPM_REGISTRY = "https://registry.npmjs.org"
NPM_UNPACK = "striplevel=1;subdir=${BP}/hotdoc/hotdoc_bootstrap_theme/node_modules"
SRC_URI += "${NPM_REGISTRY}/anchor-js/-/anchor-js-3.2.2.tgz;name=anchor-js;${NPM_UNPACK}/anchor-js \
            ${NPM_REGISTRY}/bootstrap/-/bootstrap-3.4.1.tgz;name=bootstrap;${NPM_UNPACK}/bootstrap \
            ${NPM_REGISTRY}/compare-versions/-/compare-versions-2.0.2.tgz;name=compare-versions;${NPM_UNPACK}/compare-versions \
            ${NPM_REGISTRY}/jquery/-/jquery-3.8.0.tgz;name=jquery;${NPM_UNPACK}/jquery \
            ${NPM_REGISTRY}/jquery-touchswipe/-/jquery-touchswipe-1.6.19.tgz;name=jquery-touchswipe;${NPM_UNPACK}/jquery-touchswipe \
            ${NPM_REGISTRY}/less/-/less-2.7.3.tgz;name=less;${NPM_UNPACK}/less \
            ${NPM_REGISTRY}/malihu-custom-scrollbar-plugin/-/malihu-custom-scrollbar-plugin-3.1.5.tgz;name=malihu;${NPM_UNPACK}/malihu-custom-scrollbar-plugin \
            ${NPM_REGISTRY}/mustache/-/mustache-2.3.2.tgz;name=mustache;${NPM_UNPACK}/mustache \
            ${NPM_REGISTRY}/typeahead.js/-/typeahead.js-0.11.1.tgz;name=typeahead;${NPM_UNPACK}/typeahead.js \
            git://github.com/hotdoc/bootstrap-toc.git;protocol=https;branch=gh-pages;name=bootstrap-toc;destsuffix=${BP}/hotdoc/hotdoc_bootstrap_theme/node_modules/bootstrap-toc \
            "
SRC_URI[anchor-js.sha256sum] = "176b004992c3d341e5f0891070c256862498b84736d0bd8a214f2a38ccc96e86"
SRC_URI[bootstrap.sha256sum] = "990c17dbc1560f3262b6a5404c6ed01ff5a58487b8f553663a284c37fb8ec5cc"
SRC_URI[compare-versions.sha256sum] = "38b4814feb35f7e8c4974a66d48d8a0cd26ff1099efc0e866559565c72747286"
SRC_URI[jquery.sha256sum] = "8d962d4569b757756cf21fc5f72a5185cbf299e9c5b71a6995a65f57c5a0e48f"
SRC_URI[jquery-touchswipe.sha256sum] = "378324ad430ea1b61b9237186bbe98f634ca82ae08258785aba3f5ab2248a833"
SRC_URI[less.sha256sum] = "06c0811fc8ee4db5d61d9b0e5cf5c46846264cb7b6e13cc639e51eefb15229c9"
SRC_URI[malihu.sha256sum] = "c33f961db28ef7a03222c9b032d9aa864b45b40a89169f438ad440cb5aa24897"
SRC_URI[mustache.sha256sum] = "2a755d9d05d06b12f3a90ff5a2b25f7a10081f844192f3d773f42a0101b3f256"
SRC_URI[typeahead.sha256sum] = "da9916219d539813bcbced189988fc3a569330300d1e63260251f69a7959144f"
SRCREV_bootstrap-toc = "0d481c8edf8a48c71c0fcec2f99d02613122e8c5"

DEPENDS += "libxml2 glib-2.0 json-glib flex-native cmake-native nodejs-native"

inherit pypi python_mesonpy pkgconfig

EXTRA_OEMESON += "-Dhotdoc_bootstrap_theme:offline=true"

# cmark is a CMake subproject; meson takes the host CMake only from the cross file
do_write_config:append() {
    sed -i "/^\[binaries\]/a cmake = 'cmake'" ${WORKDIR}/meson.cross
}

# meson expects the theme and cmark as wrap-git subprojects; the sdist ships
# them (at the commits the 0.18.3 tag pins) under hotdoc/ and cmark/. Copy,
# do not symlink: meson drops cmark include paths that resolve outside it.
do_configure:prepend() {
    for sub in hotdoc/hotdoc_bootstrap_theme:hotdoc_bootstrap_theme cmark:cmark; do
        rm -rf ${S}/subprojects/${sub#*:}
        cp -a ${S}/${sub%:*} ${S}/subprojects/${sub#*:}
    done
    # cmark looks for extension plugins in LIBDIR, by default its build dir
    sed -i -e 's#-DLIBDIR=\\"${CMAKE_BINARY_DIR}\\"#-DLIBDIR=\\"${PYTHON_SITEPACKAGES_DIR}/${BPN}\\"#' \
        ${S}/subprojects/cmark/src/CMakeLists.txt
}

RDEPENDS:${PN} += "clang python3-appdirs python3-dbus-deviation python3-feedgen python3-lxml python3-networkx python3-pkgconfig python3-pyyaml python3-schema python3-toposort python3-wheezy-template"

BBCLASSEXTEND = "native"
