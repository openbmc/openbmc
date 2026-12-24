SUMMARY = "Python port of markdown-it. Markdown parsing, done right!"
HOMEPAGE = "https://github.com/executablebooks/markdown-it-py"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=a38a1697260a7ad7bf29f44b362db1fc"

SRC_URI[sha256sum] = "fd3818d620986c906b06e15cd8d2013a55fe58c948ce1fe6f2ebf926145a0503"

inherit pypi python_flit_core

RDEPENDS:${PN} += "python3-mdurl"

CVE_PRODUCT = "markdown-it-py"

BBCLASSEXTEND = "native nativesdk"
