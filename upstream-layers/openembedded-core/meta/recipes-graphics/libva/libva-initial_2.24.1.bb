require libva.inc

inherit nopackages

PACKAGECONFIG ?= ""

PACKAGES = ""

do_install:append () {
	rm -f ${D}${libdir}/*.so*
}

