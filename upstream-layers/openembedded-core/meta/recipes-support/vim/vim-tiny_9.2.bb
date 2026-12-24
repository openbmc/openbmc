require vim.inc

SUMMARY += " (with tiny features)"

CVE_PRODUCT = "vim_development_group:vim vim:vim"

PACKAGECONFIG += "tiny"

do_install() {
    install -D -m 0755 ${S}/src/vim ${D}/${bindir}/vim.tiny
}

ALTERNATIVE_PRIORITY = "90"
ALTERNATIVE_TARGET = "${bindir}/vim.tiny"
