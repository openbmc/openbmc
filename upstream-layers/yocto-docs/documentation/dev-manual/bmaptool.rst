.. SPDX-License-Identifier: CC-BY-SA-2.0-UK

Flashing Images Using `bmaptool`
********************************

A fast and easy way to flash an image to a bootable device is to use
`bmaptool`, which is integrated into the OpenEmbedded build system.
`bmaptool` is a generic tool that creates a file's block map (bmap) and
then uses that map to copy the file. As compared to traditional tools
such as `dd` or `cp`, `bmaptool` can copy (or flash) large files like raw
system image files much faster.

.. note::

   -  If you are using Ubuntu or Debian distributions, you can install
      the ``bmaptool`` package using the following command and then
      use the tool without specifying ``PATH`` even from the root
      account:

      .. code-block:: console

         $ sudo apt install bmaptool

   -  If you are unable to install the ``bmaptool`` package, you will
      need to build `bmaptool` before using it. Use the following command:

      .. code-block:: console

         $ bitbake bmaptool-native -caddto_recipe_sysroot

Following, is an example that shows how to flash a Wic image. Realize
that while this example uses a Wic image, you can use `bmaptool` to flash
any type of image. Use these steps to flash an image using `bmaptool`:

#. *Update your image types:* You need to have the :term:`IMAGE_FSTYPES`
   set in image recipe, distro :term:`configuration file` or
   :ref:`structure-build-conf-local.conf` file before building your image::

      IMAGE_FSTYPES += "wic wic.bmap"

#. *Get Your Image:* Either have your image ready (pre-built with the
   :term:`IMAGE_FSTYPES`
   setting previously mentioned) or take the step to build the image:

   .. code-block:: console

      $ bitbake image

#. *Flash the Device:* Flash the device with the image by using `bmaptool`
   depending on your particular setup. The following commands assume the
   image resides in the :term:`Build Directory`'s ``deploy/images/`` area:

   -  If you installed the package for `bmaptool`, you can directly run:

      .. code-block:: console

         $ sudo bmaptool copy build-directory/tmp/deploy/images/machine/image.wic /dev/sdX

   -  Otherwise, if you built `bmaptool` with BitBake, run:

      .. code-block:: console

         $ sudo chmod a+w /dev/sdX       # get write access to the media, needed only once after booting
         $ oe-run-native bmaptool-native bmaptool copy build-directory/tmp/deploy/images/machine/image.wic /dev/sdX

For help on the ``bmaptool`` command, use the following command:

.. code-block:: console

   $ bmaptool --help

.. note::

   Earlier releases of Ubuntu and Debian had a package named
   ``bmap-tools``; you can still install by this name as this
   is simply a transitional package which exists solely to
   ensure backward compatibility and smooth upgrades from
   older installations.
