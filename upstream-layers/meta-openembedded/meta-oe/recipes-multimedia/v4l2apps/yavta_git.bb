SUMMARY = "Yet Another V4L2 Test Application"
LICENSE = "GPL-2.0-only"
LIC_FILES_CHKSUM = "file://COPYING.GPL;md5=570a9b3749dd0463a1778803b12a6dce"

SRC_URI = "git://git.ideasonboard.com/camera/yavta.git;branch=master;protocol=https \
          "
SRCREV = "a6bb840d777a9a5aacce98112251aebd1b3e11f2"

PV = "0.0"

# Upstream repo does not tag
UPSTREAM_CHECK_COMMITS = True

inherit meson
