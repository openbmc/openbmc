DESCRIPTION = "Compatibility API between asyncio/Twisted/Trollius"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=f3b6f0e9bfce02a086e4ddfbc8504e33"

SRC_URI[sha256sum] = "036e11153f7cf73351ad4d001dbda3b139941cac0708a39b8fb663482383d3d9"

inherit pypi python_setuptools_build_meta python_hatchling

RDEPENDS:${PN} += " \
    python3-twisted \
"
