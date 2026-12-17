require python3-django.inc
inherit python_setuptools_build_meta

SRC_URI[sha256sum] = "54959d52de552eca94266c7d1ca5eff780245457432b0e8c4b26d43637bbc04e"

# Set DEFAULT_PREFERENCE so that the LTS version of django is built by
# default. To build the 6.x branch,
# PREFERRED_VERSION_python3-django = "6.0.%" can be added to local.conf
DEFAULT_PREFERENCE = "-1"
