require cryptodev.inc

SUMMARY = "A /dev/crypto device driver header file"

do_compile[noexec] = True

do_install() {
	oe_runmake headers_install DESTDIR="${D}"
}

ALLOW_EMPTY:${PN} = True
BBCLASSEXTEND = "native nativesdk"
