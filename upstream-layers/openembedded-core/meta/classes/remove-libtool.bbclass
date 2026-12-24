#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

# This class removes libtool .la files after do_install

REMOVE_LIBTOOL_LA ?= True

remove_libtool_la() {
	if [ "${@bb.utils.to_boolean(d.getVar('REMOVE_LIBTOOL_LA'), True)}" = "True" ]; then
		find "${D}" -ignore_readdir_race -name "*.la" -delete
	fi
}

do_install[postfuncs] += "remove_libtool_la"
