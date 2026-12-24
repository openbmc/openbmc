meta-tpm layer
==============

The bbappend files for some recipes (e.g. linux-yocto) in this layer need
to have 'tpm' or 'tpm2' in DISTRO_FEATURES to have effect.  In general, it
is likely that you want 'tpm2' for newer TPM 2.0 support.
To enable them, you can select either the 'meta-tpm/tpm' or 'meta-tpm/tpm2'
configuration fragments (or both) with 'bitbake-config-build enable-fragment'
if using bitbake-setup.  Otherwise, you can add the fragments to your local
configuration with the line:

  OE_FRAGMENTS += "meta-tpm/tpm"

or:

  OE_FRAGMENTS += "meta-tpm/tpm2"

If for some reason you cannot use the configuration fragments, you can fall
back to adding the distro features directly in your local configuration, e.g.:

  DISTRO_FEATURES:append = " tpm2"

If meta-tpm is included, but neither fragment is enabled, a warning is printed
at parse time:

  WARNING: Layer meta-tpm recommends one of the fragments
    {'meta-tpm/tpm2', 'meta-tpm/tpm'} to be enabled but none are

If you know what you are doing, this warning can be disabled by setting the
following variable in your configuration:

  LAYER_FRAGMENTS_OPTED_OUT = "meta-tpm/tpm meta-tpm/tpm2"


This layer contains base TPM recipes.

Dependencies
============

This layer depends on:

  URI: git://git.openembedded.org/openembedded-core
  branch: master
  revision: HEAD
  prio: default

  URI: git://git.openembedded.org/meta-openembedded/meta-oe
  branch: master
  revision: HEAD
  prio: default

Adding the meta-tpm layer to your build
========================================

In order to use this layer, you need to make the build system aware of
it.

Assuming this layer exists at the top-level of your
yocto build tree, you can add it to the build system by adding the
location of the meta-tpm layer to bblayers.conf, along with any
other layers needed. e.g.:

  BBLAYERS ?= " \
    /path/to/oe-core/meta \
    /path/to/meta-openembedded/meta-oe \
    /path/to/layer/meta-tpm \


Maintenance
-----------

Send pull requests, patches, comments or questions to yocto-patches@lists.yoctoproject.org  

When sending single patches, please using something like:
'git send-email -1 --to yocto-patches@lists.yoctoproject.org --subject-prefix=meta-security][PATCH'

These values can be set as defaults for this repository:

$ git config sendemail.to yocto-patches@lists.yoctoproject.org
$ git config format.subjectPrefix meta-security][PATCH

Now you can just do 'git send-email origin/master' to send all local patches.

Maintainers:    
Scott Murray <scott.murray@konsulko.com>
Marta Rybczynska <rybczynska@gmail.com>


License
=======

All metadata is MIT licensed unless otherwise stated. Source code included
in tree for individual recipes is under the LICENSE stated in each recipe
(.bb file) unless otherwise stated.
