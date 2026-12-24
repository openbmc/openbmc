require boost-${PV}.inc
require boost.inc

SRC_URI += "file://0001-Don-t-set-up-arch-instruction-set-flags-we-do-that-o.patch \
           file://0001-dont-setup-compiler-flags-m32-m64.patch \
           file://0001-Avoid-initializing-character-variable-from-NULL.patch \
           "
