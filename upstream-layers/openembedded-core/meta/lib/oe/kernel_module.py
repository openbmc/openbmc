#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

# The kernel tools from KERNEL_TOOLCHAIN_ARGS, as a dict for an environment
def kernel_toolchain_env(d):
    import shlex
    return dict(a.split('=', 1) for a in shlex.split(d.getVar('KERNEL_TOOLCHAIN_ARGS')))

# Set up the environment for building kernel modules
def kernel_module_os_env(d, env_dict):
    env_dict['CFLAGS'] = ''
    env_dict['CPPFLAGS'] = ''
    env_dict['CXXFLAGS'] = ''
    env_dict['LDFLAGS'] = ''

    env_dict['KERNEL_PATH'] = d.getVar('STAGING_KERNEL_DIR')
    env_dict['KERNEL_SRC'] = d.getVar('STAGING_KERNEL_DIR')
    env_dict['KERNEL_VERSION'] = d.getVar('KERNEL_VERSION')
    env_dict.update(kernel_toolchain_env(d))
    env_dict['O'] = d.getVar('STAGING_KERNEL_BUILDDIR')
    kbuild_extra_symbols = d.getVar('KBUILD_EXTRA_SYMBOLS')
    if kbuild_extra_symbols:
        env_dict['KBUILD_EXTRA_SYMBOLS'] = kbuild_extra_symbols
    else:
        env_dict['KBUILD_EXTRA_SYMBOLS'] = ''
