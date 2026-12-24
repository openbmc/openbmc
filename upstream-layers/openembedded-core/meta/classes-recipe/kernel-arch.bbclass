#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

# Set TARGET_??_KERNEL_ARCH in the machine .conf to set architecture
# specific options necessary for building the kernel and modules.
TARGET_CC_KERNEL_ARCH ?= ""
TARGET_LD_KERNEL_ARCH ?= ""
TARGET_AR_KERNEL_ARCH ?= ""
TARGET_OBJCOPY_KERNEL_ARCH ?= ""
KERNEL_MODULE_INSTALL_PREFIX ?= "${nonarch_base_libdir}/modules/${KERNEL_VERSION}"

KERNEL_CC:toolchain-gcc = "${CCACHE}${HOST_PREFIX}gcc ${TARGET_CC_KERNEL_ARCH} \
 -fuse-ld=bfd ${DEBUG_PREFIX_MAP} \
 -ffile-prefix-map=${STAGING_KERNEL_DIR}=${KERNEL_SRC_PATH} \
 -ffile-prefix-map=${STAGING_KERNEL_BUILDDIR}=${KERNEL_SRC_PATH} \
"
KERNEL_LD:toolchain-gcc = "${HOST_PREFIX}ld.bfd ${TARGET_LD_KERNEL_ARCH}"
KERNEL_AR:toolchain-gcc = "${HOST_PREFIX}ar ${TARGET_AR_KERNEL_ARCH}"
# arch/powerpc/Makefile adds --synthetic to NM, which a command line NM
# overrides, so pass it here
KERNEL_NM:toolchain-gcc = "${HOST_PREFIX}nm${@' --synthetic' if oe.kernel.map_kernel_arch(d) == 'powerpc' else ''}"
KERNEL_OBJCOPY:toolchain-gcc = "${HOST_PREFIX}objcopy ${TARGET_OBJCOPY_KERNEL_ARCH}"
# Code in package.py can't handle options on KERNEL_STRIP
KERNEL_STRIP:toolchain-gcc = "${HOST_PREFIX}strip"


KERNEL_CC:toolchain-clang = "${CCACHE}clang ${TARGET_CC_KERNEL_ARCH} \
 ${DEBUG_PREFIX_MAP} \
 -ffile-prefix-map=${STAGING_KERNEL_DIR}=${KERNEL_SRC_PATH} \
 -ffile-prefix-map=${STAGING_KERNEL_BUILDDIR}=${KERNEL_SRC_PATH} \
"
KERNEL_LD:toolchain-clang = "${@bb.utils.contains('DISTRO_FEATURES', 'ld-is-lld', 'ld.lld', '${HOST_PREFIX}ld.bfd', d)} ${TARGET_LD_KERNEL_ARCH}"
KERNEL_AR:toolchain-clang = "llvm-ar ${TARGET_AR_KERNEL_ARCH}"
KERNEL_NM:toolchain-clang = "llvm-nm"
KERNEL_OBJCOPY:toolchain-clang = "llvm-objcopy ${TARGET_OBJCOPY_KERNEL_ARCH}"
KERNEL_STRIP:toolchain-clang = "llvm-strip"
KERNEL_TOOLCHAIN ?= "gcc"

# The tools kbuild must use, as VAR="value" assignments. Every make
# invocation on the kernel tree takes them as arguments, shell callers as
# an environment prefix, and python callers through
# oe.kernel_module.kernel_toolchain_env(). Add a tool here, not at the
# callsites.
KERNEL_TOOLCHAIN_ARGS = 'CC="${KERNEL_CC}" LD="${KERNEL_LD}" AR="${KERNEL_AR}" NM="${KERNEL_NM}" OBJCOPY="${KERNEL_OBJCOPY}" STRIP="${KERNEL_STRIP}"'
TOOLCHAIN = "${KERNEL_TOOLCHAIN}"

export KBUILD_BUILD_VERSION = "1"
export KBUILD_BUILD_USER ?= "oe-user"
export KBUILD_BUILD_HOST ?= "oe-host"
