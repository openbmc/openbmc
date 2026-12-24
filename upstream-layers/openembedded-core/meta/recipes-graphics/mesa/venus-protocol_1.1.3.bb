SUMMARY = "Venus protocol headers for Vulkan over virtio-gpu"
DESCRIPTION = "Venus is the protocol used to serialize Vulkan commands \
between a guest Vulkan driver and a host renderer over virtio-gpu. This \
package provides the C headers generated from the protocol definition, \
which are used to build the Mesa Venus Vulkan driver."
HOMEPAGE = "https://gitlab.freedesktop.org/virgl/venus-protocol"
BUGTRACKER = "https://gitlab.freedesktop.org/virgl/venus-protocol/-/issues"
SECTION = "graphics"

LICENSE = "MIT AND (Apache-2.0 OR MIT)"
# Use meson.build for MIT license checksum temporarily; future releases will include a LICENSE file.
LIC_FILES_CHKSUM = "file://meson.build;beginline=1;endline=2;md5=7e736041c5167e57165490a93689761e \
                    file://xmls/vk.xml;beginline=4;endline=5;md5=6784716613b13820761ca251591ef4e1"

SRC_URI = "git://gitlab.freedesktop.org/virgl/venus-protocol.git;protocol=https;branch=main;tag=v${PV} \
           file://0001-templates-Initialize-ret-before-passing-it-to-vn_size.patch \
           "
SRCREV = "ca19b6358d7cc491bc3e4de76f04c6700876a8fa"

DEPENDS = "python3-mako-native"

inherit meson pkgconfig python3native
