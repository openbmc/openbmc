# nodejs 26 added LIEF (used only for single executable applications). On
# ppc64le build hosts, node's '-mminimal-toc' flag makes the assembler fail
# on large LIEF objects with "operand out of range". We only use nodejs-native
# as a build tool and do not need single executable application support.
ARCHFLAGS:append:class-native = "${@' --without-lief' if d.getVar('BUILD_ARCH') in ('ppc64le', 'powerpc64le') else ''}"
