SUMMARY = "Epeg is a small library for handling thumbnails"
DESCRIPTION = "Insanely fast JPEG/ JPG thumbnail scaling with the minimum fuss and CPU overhead. It makes use of libjpeg features of being able to load an image by only decoding the DCT coefficients needed to reconstruct an image of the size desired."
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://COPYING;md5=e7732a9290ea1e4b034fdc15cf49968d \
                    file://COPYING-PLAIN;md5=f59cacc08235a546b0c34a5422133035"
DEPENDS = "jpeg libexif"

SRC_URI = "git://github.com/mattes/epeg.git;branch=master;protocol=https"
SRCREV = "17bbae0f0a0b777e5fb01e0d16891e07153a41eb"

# PV is just "git", so it can never be compared against the upstream v0.9.x
# tags. SRCREV is pinned to master HEAD (== tag v0.9.3), so track commits.
UPSTREAM_CHECK_COMMITS = True

inherit autotools pkgconfig
