DESCRIPTION = "Compatibility API between asyncio/Twisted/Trollius"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=f3b6f0e9bfce02a086e4ddfbc8504e33"

SRC_URI[sha256sum] = "00b0da63035300c8b678b68aee4a8eaa6532e14c9452936967169bb22a691ab1"

inherit pypi python_setuptools_build_meta python_hatchling

RDEPENDS:${PN} += " \
    python3-twisted \
"
