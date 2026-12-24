#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

inherit ptest

EXTRA_OECONF:append = " ${@'--enable-installed-tests' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else '--disable-installed-tests'}"

FILES:${PN}-ptest += "${libexecdir}/installed-tests/ \
                      ${datadir}/installed-tests/"

RDEPENDS:${PN}-ptest += "gnome-desktop-testing"
