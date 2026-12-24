SUMMARY = "Easy VCS-based management of project version strings"
HOMEPAGE = "https://github.com/python-versioneer/python-versioneer"
SECTION = "devel/python"

LICENSE = "Unlicense"
LIC_FILES_CHKSUM = "file://LICENSE;md5=f4c62131f879a8445e16a7f265aea635"

SRC_URI[sha256sum] = "697506f246140c80859e5ea4b1433fd80eff649a806e7cfc853f64fb3fc056a8"

inherit pypi python_setuptools_build_meta

RDEPENDS:${PN} += "\
    python3-json \
    python3-netclient \
    python3-tomllib \
"

BBCLASSEXTEND = "native nativesdk"
