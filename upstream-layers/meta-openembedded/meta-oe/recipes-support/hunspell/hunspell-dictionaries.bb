SUMMARY = "Hunspell dictionaries used by Maliit"

#Provided by Titus Wormer (wooorm) https://github.com/wooorm/dictionaries

# The single package ships all dictionaries, so it carries all their licenses
LICENSE = "${@' AND '.join(sorted(set(['(%s)' % l if ' ' in l else l for l in (d.getVarFlags('HUNSPELL_DICT_LICENSE') or dict()).values()])))}"
HUNSPELL_DICT_LICENSE[bg] = "GPL-2.0-only OR LGPL-2.1-only OR MPL-1.1"
HUNSPELL_DICT_LICENSE[br] = "GPL-2.0-only OR LGPL-2.1-only OR MPL-1.1"
HUNSPELL_DICT_LICENSE[ca] = "GPL-2.0-or-later OR LGPL-2.1-or-later"
HUNSPELL_DICT_LICENSE[ca-valencia] = "GPL-2.0-or-later OR LGPL-2.1-or-later"
HUNSPELL_DICT_LICENSE[cs] = "GPL-2.0-only"
HUNSPELL_DICT_LICENSE[cy] = "LGPL-3.0-or-later"
HUNSPELL_DICT_LICENSE[da] = "GPL-2.0-only OR LGPL-2.1-only OR MPL-1.1"
HUNSPELL_DICT_LICENSE[de] = "GPL-2.0-only OR GPL-3.0-only"
HUNSPELL_DICT_LICENSE[de-AT] = "GPL-2.0-only OR GPL-3.0-only"
HUNSPELL_DICT_LICENSE[de-CH] = "GPL-2.0-only OR GPL-3.0-only"
HUNSPELL_DICT_LICENSE[el] = "GPL-2.0-only OR LGPL-2.1-only OR MPL-1.1"
HUNSPELL_DICT_LICENSE[el-polyton] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[en] = "LicenseRef-SCOWL"
HUNSPELL_DICT_LICENSE[en-AU] = "LicenseRef-SCOWL"
HUNSPELL_DICT_LICENSE[en-CA] = "LicenseRef-SCOWL"
HUNSPELL_DICT_LICENSE[en-GB] = "LicenseRef-SCOWL"
HUNSPELL_DICT_LICENSE[en-ZA] = "LGPL-2.1-only"
HUNSPELL_DICT_LICENSE[eo] = "GPL-2.0-only"
HUNSPELL_DICT_LICENSE[es] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-AR] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-BO] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-CL] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-CO] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-CR] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-CU] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-DO] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-EC] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-GT] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-HN] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-MX] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-NI] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-PA] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-PE] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-PH] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-PR] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-PY] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-SV] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-US] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-UY] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[es-VE] = "GPL-3.0-or-later OR LGPL-3.0-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[et] = "LGPL-2.1-only"
HUNSPELL_DICT_LICENSE[eu] = "GPL-2.0-only"
HUNSPELL_DICT_LICENSE[fa] = "Apache-2.0"
HUNSPELL_DICT_LICENSE[fo] = "GPL-2.0-only OR LGPL-2.1-only OR MPL-1.1"
HUNSPELL_DICT_LICENSE[fr] = "MPL-2.0"
HUNSPELL_DICT_LICENSE[fur] = "GPL-2.0-only"
HUNSPELL_DICT_LICENSE[fy] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[ga] = "GPL-2.0-or-later"
HUNSPELL_DICT_LICENSE[gd] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[gl] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[he] = "AGPL-3.0-only"
HUNSPELL_DICT_LICENSE[hr] = "LGPL-2.1-only OR SISSL"
HUNSPELL_DICT_LICENSE[hu] = "GPL-2.0-or-later OR LGPL-2.1-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[hy] = "GPL-2.0-or-later OR LGPL-2.1-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[hyw] = "GPL-2.0-or-later OR LGPL-2.1-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[ia] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[ie] = "Apache-2.0"
HUNSPELL_DICT_LICENSE[is] = "CC-BY-SA-3.0 AND CC-BY-4.0"
HUNSPELL_DICT_LICENSE[it] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[ka] = "MIT"
HUNSPELL_DICT_LICENSE[ko] = "GPL-3.0-or-later"
HUNSPELL_DICT_LICENSE[la] = "GPL-2.0-only"
HUNSPELL_DICT_LICENSE[lb] = "EUPL-1.1"
HUNSPELL_DICT_LICENSE[lt] = "BSD-3-Clause"
HUNSPELL_DICT_LICENSE[ltg] = "LGPL-2.1-only"
HUNSPELL_DICT_LICENSE[lv] = "LGPL-2.1-or-later"
HUNSPELL_DICT_LICENSE[mk] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[mn] = "LPPL-1.3c"
HUNSPELL_DICT_LICENSE[nb] = "GPL-2.0-only"
HUNSPELL_DICT_LICENSE[nds] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[ne] = "LGPL-2.1-only"
HUNSPELL_DICT_LICENSE[nl] = "BSD-3-Clause OR CC-BY-3.0"
HUNSPELL_DICT_LICENSE[nn] = "GPL-2.0-only"
HUNSPELL_DICT_LICENSE[oc] = "GPL-2.0-or-later"
HUNSPELL_DICT_LICENSE[pl] = "GPL-3.0-only OR LGPL-3.0-only OR MPL-2.0"
HUNSPELL_DICT_LICENSE[pt] = "LGPL-3.0-only OR MPL-2.0"
HUNSPELL_DICT_LICENSE[pt-PT] = "GPL-2.0-only OR LGPL-2.1-only OR MPL-1.1"
HUNSPELL_DICT_LICENSE[ro] = "GPL-2.0-or-later OR LGPL-2.1-or-later OR MPL-1.1"
HUNSPELL_DICT_LICENSE[ru] = "LicenseRef-hunspell-ru"
HUNSPELL_DICT_LICENSE[rw] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[sk] = "GPL-2.0-only OR LGPL-2.1-only OR MPL-1.1"
HUNSPELL_DICT_LICENSE[sl] = "GPL-3.0-only OR LGPL-2.1-only"
HUNSPELL_DICT_LICENSE[sr] = "LGPL-2.1-or-later OR MPL-1.1 OR GPL-2.0-or-later OR CC-BY-SA-3.0"
HUNSPELL_DICT_LICENSE[sr-Latn] = "LGPL-2.1-or-later OR MPL-1.1 OR GPL-2.0-or-later OR CC-BY-SA-3.0"
HUNSPELL_DICT_LICENSE[sv] = "LGPL-3.0-only"
HUNSPELL_DICT_LICENSE[sv-FI] = "LGPL-3.0-only"
HUNSPELL_DICT_LICENSE[tk] = "Apache-2.0"
HUNSPELL_DICT_LICENSE[tlh] = "Apache-2.0"
HUNSPELL_DICT_LICENSE[tlh-Latn] = "Apache-2.0"
HUNSPELL_DICT_LICENSE[tr] = "MIT"
HUNSPELL_DICT_LICENSE[uk] = "GPL-3.0-only"
HUNSPELL_DICT_LICENSE[vi] = "GPL-3.0-only"
NO_GENERIC_LICENSE[SCOWL] = "dictionaries/en/license"
NO_GENERIC_LICENSE[hunspell-ru] = "dictionaries/ru/license"

LIC_FILES_CHKSUM = " \
    file://dictionaries/bg/license;md5=ab14e2ded1a43b84be9aba2be64b9814 \
    file://dictionaries/br/license;md5=3b195b46e913cce9e7a066ae4693bf1a \
    file://dictionaries/ca/license;md5=258889e1f6f372da894d62097c6ad2f0 \
    file://dictionaries/ca-valencia/license;md5=258889e1f6f372da894d62097c6ad2f0 \
    file://dictionaries/cs/license;md5=bda710bcb16c0070c7657ac654eb47ee \
    file://dictionaries/cy/license;md5=55c0c862cf5b51b63c379c57c9ac009f \
    file://dictionaries/da/license;md5=6e887c523b93db7dac9d61324fdf1895 \
    file://dictionaries/de/license;md5=a03d823e8cd00fd71c9ba18b8ec4ccf1 \
    file://dictionaries/de-AT/license;md5=a03d823e8cd00fd71c9ba18b8ec4ccf1 \
    file://dictionaries/de-CH/license;md5=a03d823e8cd00fd71c9ba18b8ec4ccf1 \
    file://dictionaries/el/license;md5=90b757dd77b1ebbf473eef31037a59e8 \
    file://dictionaries/el-polyton/license;md5=d952bcbf1c67129920f03536197c7281 \
    file://dictionaries/en/license;md5=f3de6f072027e4e3870905701be6a60d \
    file://dictionaries/en-AU/license;md5=7fbb9000b35faf4db645e8cc464a500a \
    file://dictionaries/en-CA/license;md5=13d98a906748adef6223bf1216a4a2a0 \
    file://dictionaries/en-GB/license;md5=1e0c1a20abcd42e782544b312cb99822 \
    file://dictionaries/en-ZA/license;md5=56e4b4ca965de3bba6db42494cc34576 \
    file://dictionaries/eo/license;md5=eb723b61539feef013de476e68b5c50a \
    file://dictionaries/es/license;md5=780c0398f572e1665f335599c36531fe \
    file://dictionaries/es-AR/license;md5=bcfbe6c6e7804da76d593ad56da744a7 \
    file://dictionaries/es-BO/license;md5=9dcf25f69de1568c602edb4e4a1a8e1f \
    file://dictionaries/es-CL/license;md5=adedae1fc264750c7236f906a10627d0 \
    file://dictionaries/es-CO/license;md5=0a4370cf4dd6135351cf1fa6b141b3dc \
    file://dictionaries/es-CR/license;md5=33f4178a7dd73d8b979f27cfb81e3b23 \
    file://dictionaries/es-CU/license;md5=472fb0cef1ca9f16b2a662929071f12d \
    file://dictionaries/es-DO/license;md5=dcb9ed3c9ef369bad7c89b6a103ad99b \
    file://dictionaries/es-EC/license;md5=53ae19e78675193436cc403ad8a9376e \
    file://dictionaries/es-GT/license;md5=b698dc644c63cf6813382d51de28d0de \
    file://dictionaries/es-HN/license;md5=aa26008887d6d0cf251b65a242450cd2 \
    file://dictionaries/es-MX/license;md5=97e5bfc55fd41c37ad134d3244c0c8b6 \
    file://dictionaries/es-NI/license;md5=6ab676dcf646695e9900dbf4267e03ab \
    file://dictionaries/es-PA/license;md5=7b3b8d8336b9501260b73c4b7738b393 \
    file://dictionaries/es-PE/license;md5=715309e3f4f857dc820d7a63502d9c04 \
    file://dictionaries/es-PH/license;md5=775a03d9651a0a1d518b46f02dc8a4ae \
    file://dictionaries/es-PR/license;md5=58fa2cf1bf0661807c9929b990ee22c3 \
    file://dictionaries/es-PY/license;md5=ff0c9b21bd4179fbd1d664a0b9fbdbf1 \
    file://dictionaries/es-SV/license;md5=4fd7413a3fd91e825019f3a4295231a8 \
    file://dictionaries/es-US/license;md5=59daddb916001feb166b6e05f7206b1f \
    file://dictionaries/es-UY/license;md5=fc3b972799d6400f0aecc807f357df4f \
    file://dictionaries/es-VE/license;md5=da4751ac4b5adbf8438419be9900bf26 \
    file://dictionaries/et/readme.md;md5=884313b410e0007ca6ff0ea53332de19 \
    file://dictionaries/eu/readme.md;md5=40c69f941e7e2bde82ec157693494e4a \
    file://dictionaries/fa/license;md5=6e4136e27a82f58691a0f48ec8900299 \
    file://dictionaries/fo/license;md5=fa9ce505d07423c9f8e6c1073f4806c2 \
    file://dictionaries/fr/license;md5=c273d1ddf4e7cf1655a187630ce2da70 \
    file://dictionaries/fur/license;md5=28ac8c6e75d6c44b60016a8c850036e3 \
    file://dictionaries/fy/license;md5=1ebbd3e34237af26da5dc08a4e440464 \
    file://dictionaries/ga/license;md5=78117b0afa2aba1dbce3409193025268 \
    file://dictionaries/gd/license;md5=b5f39c26d691733095323a59d0f02216 \
    file://dictionaries/gl/license;md5=d32239bcb673463ab874e80d47fae504 \
    file://dictionaries/he/license;md5=e627dcdf6878e7eca4454e39d1489271 \
    file://dictionaries/hr/license;md5=d19ed8f1a3905000008434c99afca234 \
    file://dictionaries/hu/license;md5=237af7f7333c9c8c84e6ccf78453e092 \
    file://dictionaries/hy/license;md5=c690b6bc807de0a6dcd62db030843ee4 \
    file://dictionaries/hyw/license;md5=c690b6bc807de0a6dcd62db030843ee4 \
    file://dictionaries/ia/license;md5=25c37bbb54f9ab5da9b4bcdda2e2f68e \
    file://dictionaries/ie/license;md5=fa818a259cbed7ce8bc2a22d35a464fc \
    file://dictionaries/is/license;md5=db5e38a312b91d717561514767c95999 \
    file://dictionaries/it/license;md5=31d06285633a89f4d0267895ef8b7107 \
    file://dictionaries/ka/license;md5=7c788afe12f982ec65d9224c90230d13 \
    file://dictionaries/ko/license;md5=83ecdf4b362467e1cbcd88e4176ba555 \
    file://dictionaries/la/license;md5=9bc08ae2930eb806cee44bbae905b7ba \
    file://dictionaries/lb/license;md5=be38dce002ece72c8c70afc07e167f30 \
    file://dictionaries/lt/license;md5=b11f6bb75ec65cc6ec09893163f0166c \
    file://dictionaries/ltg/license;md5=72c786f9d43bb07c101766457fcf6435 \
    file://dictionaries/lv/license;md5=2c5a571f78681be7aa1e4c3cbf1d36f2 \
    file://dictionaries/mk/license;md5=c05a3747d4c871f3c6378909668ec72d \
    file://dictionaries/mn/license;md5=4312a210e904ac1fd8366fe1457ae51c \
    file://dictionaries/nb/license;md5=6b50c67a5ee9ba5af1b4ab6c009b66f2 \
    file://dictionaries/nds/license;md5=08c69ee106e67a1085d45dc723ae5396 \
    file://dictionaries/ne/license;md5=620e39f1aec72b0bdbc922128dd08267 \
    file://dictionaries/nl/license;md5=f900d4cb6939c39abba8552672f21af2 \
    file://dictionaries/nn/license;md5=9d372c99817cb42bdd1f6c0acb7f4d11 \
    file://dictionaries/oc/license;md5=f3577d23b0ab0f625e6d45538ebc979c \
    file://dictionaries/pl/license;md5=5d0961c4eee8448d5f3738b1ff04ebe8 \
    file://dictionaries/pt/license;md5=939ff1fc1cd2149b777a2b26649631f5 \
    file://dictionaries/pt-PT/license;md5=53d8ed71b4053ef0ccfcf6b3f89880a8 \
    file://dictionaries/ro/license;md5=d96afbb32900266a60e9222084fc1510 \
    file://dictionaries/ru/license;md5=1c536d7928e3d2df4a3c45baa0b5b9e0 \
    file://dictionaries/rw/license;md5=784d7dc7357bd924e8d5642892bf1b6b \
    file://dictionaries/sk/license;md5=3382b8a599edd47284e8e0e35030996a \
    file://dictionaries/sl/license;md5=4965d53062ea2045837facf483475ac7 \
    file://dictionaries/sr/license;md5=9fe166a0d10e0f01627d2bb3375fa3ea \
    file://dictionaries/sr-Latn/license;md5=714d2fd0151abe45fa33c4f4923730be \
    file://dictionaries/sv/license;md5=b590c2164d47f5f8327ca57a41819889 \
    file://dictionaries/sv-FI/license;md5=b590c2164d47f5f8327ca57a41819889 \
    file://dictionaries/tk/license;md5=86d3f3a95c324c9479bd8986968f4327 \
    file://dictionaries/tlh/license;md5=2a944942e1496af1886903d274dedb13 \
    file://dictionaries/tlh-Latn/license;md5=2a944942e1496af1886903d274dedb13 \
    file://dictionaries/tr/license;md5=0b66518ffaec3fce63376c2079173554 \
    file://dictionaries/uk/license;md5=7702f203b58979ebbc31bfaeb44f219c \
    file://dictionaries/vi/license;md5=8d9ecb4e7577ce760029786aba7ecec5 \
"

RDEPENDS:${PN} = "hunspell"

PV = "0.0.0+git"
SRCREV = "8cfea406b505e4d7df52d5a19bce525df98c54ab"
SRC_URI = "git://github.com/wooorm/dictionaries.git;branch=main;protocol=https"

# Upstream repo does not tag
UPSTREAM_CHECK_COMMITS = True


do_install() {
    for LANGUAGE in `ls -d1 ${S}/dictionaries/*` ; do
        LANGUAGE_DIR=`basename $LANGUAGE | sed 's:-:_:'`
        install -D -m0644 $LANGUAGE/index.dic ${D}${datadir}/hunspell/$LANGUAGE_DIR.dic
        install -D -m0644 $LANGUAGE/index.aff ${D}${datadir}/hunspell/$LANGUAGE_DIR.aff
        if [ -e $LANGUAGE/license ]; then
            install -D -m0644 $LANGUAGE/license ${D}${datadir}/hunspell/LICENSE-$LANGUAGE_DIR
        fi
    done
    # Upstream renamed these dictionaries; keep the old names working
    for compat in en_US:en pt_BR:pt hy_arevela:hy hy_arevmda:hyw; do
        for ext in dic aff; do
            ln -sf ${compat#*:}.$ext ${D}${datadir}/hunspell/${compat%:*}.$ext
        done
    done
}

FILES:${PN} = "${datadir}/hunspell"
