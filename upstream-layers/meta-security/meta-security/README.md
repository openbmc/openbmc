Master-next: [pipeline status](https://gitlab.com/ygreky/meta-security/-/pipelines)
Master: [pipeline status](https://gitlab.com/ygreky/meta-security/-/pipelines)

Meta-security
=============

The bbappend files for some recipes (e.g. linux-yocto) in this layer need
to have 'security' in DISTRO_FEATURES to have effect.
To enable them, you can select the 'meta-security/security' configuration
fragment with 'bitbake-config-build enable-fragment' if using
bitbake-setup.  Otherwise, you can add the fragment to your local
configuration with the line:

  OE_FRAGMENTS += "meta-security/security"

If for some reason you cannot use the configuration fragment, you can fall
back to adding the distro feature directly in your local configuration:

  DISTRO_FEATURES:append = " security"

If meta-security is included, but the 'security' fragment is not enabled,
a warning is printed at parse time:

  WARNING: Layer meta-security recommends one of the fragments
    {'meta-security/security'} to be enabled but none are

If you know what you are doing, this warning can be disabled by setting the
following variable in your configuration:

  LAYER_FRAGMENTS_OPTED_OUT = "meta-security/security"

This layer provides security tools, hardening tools for Linux kernels
and libraries for implementing security mechanisms.

Dependencies
============

This layer depends on:

  URI: https://git.openembedded.org/openembedded-core
  branch: [same one as checked out for this layer]

  URI: https://git.openembedded.org/meta-openembedded
  branch: [same one as checked out for this layer]

Adding the security layer to your build
========================================

In order to use this layer, you need to make the build system aware of
it.

Assuming the security layer exists at the top-level of your
yocto build tree, you can add it to the build system by adding the
location of the security layer to bblayers.conf, along with any
other layers needed. e.g.:

  BBLAYERS ?= " \
    /path/to/oe-core/meta \
    /path/to/meta-openembedded/meta-oe \
    /path/to/layer/meta-security/meta-security"

Optional Dynamic layer dependancy
======================================

  URI: https://git.openembedded.org/meta-openembedded/meta-oe

  URI: https://git.openembedded.org/meta-openembedded/meta-perl

  URI: https://git.openembedded.org/meta-openembedded/meta-python

  BBLAYERS += "/path/to/layer/meta-openembedded/meta-oe"
  BBLAYERS += "/path/to/layer/meta-openembedded/meta-perl"
  BBLAYERS += "/path/to/layer/meta-openembedded/meta-python"

This will activate the dynamic-layer mechanism.



Maintenance
======================================

Send pull requests, patches, comments or questions to yocto-patches@lists.yoctoproject.org  

When sending single patches, please using something like:
'git send-email -1 --to yocto-patches@lists.yoctoproject.org --subject-prefix=meta-security][PATCH'

These values can be set as defaults for this repository:

$ git config sendemail.to yocto-patches@lists.yoctoproject.org
$ git config format.subjectPrefix meta-security][PATCH

Now you can just do 'git send-email origin/master' to send all local patches.

For pull requests, please use create-pull-request and send-pull-request. 

Maintainers:
Scott Murray <scott.murray@konsulko.com>
Marta Rybczynska <rybczynska@gmail.com>


License
=======

All metadata is MIT licensed unless otherwise stated. Source code included
in tree for individual recipes is under the LICENSE stated in each recipe
(.bb file) unless otherwise stated.
