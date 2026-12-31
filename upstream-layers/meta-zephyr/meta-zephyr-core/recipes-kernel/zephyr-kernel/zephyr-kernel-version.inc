# Default Zephyr version built by the zephyr-kernel recipes.
#
# This used to be set in conf/layer.conf, but layer.conf can only set
# variables listed in LAYER_PASSTHROUGH_VARS_PREFIXES, which does not include
# PREFERRED_VERSION. It is kept here, rather than in conf/layervars.conf, so
# that out-of-tree Zephyr applications in other layers (which inherit
# zephyr-sample) get the same default.
#
# Override it from local.conf, a distro/machine configuration or a config
# fragment, e.g.:
#   PREFERRED_VERSION_zephyr-kernel = "3.7.0"
# A .bbappend can not override it, as it selects which version specific
# include files are required while the recipe is parsed.
PREFERRED_VERSION_zephyr-kernel ??= "4.5.0"
