SUMMARY = "Python library for calculating contours of 2D quadrilateral grids"
DESCRIPTION = "ContourPy calculates the contour lines and filled contours of \
2D quadrilateral grids. It is written in C++ and wrapped using pybind11, and \
is the contouring library used by Matplotlib."
HOMEPAGE = "https://github.com/contourpy/contourpy"
SECTION = "devel/python"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=0ecd4c4fa2e4bef30376208d357f2cf9"

SRC_URI += "file://run-ptest"
SRC_URI[sha256sum] = "20156f5a1ac4f8ce02656e39a61e82164a3d359796dc8026f75b062783d500e1"

inherit pkgconfig pypi python_mesonpy ptest-python-pytest

DEPENDS += "python3-pybind11 python3-pybind11-native"

EXTRA_OEMESON += "-Dwerror=false"

do_configure:append() {
    # Do not record the paths of the build machine in the package
    sed -i -E 's#@(python_path|build_dir|source_dir|build_options|compile_command)@#unknown#' \
        ${S}/lib/contourpy/util/_build_config.py.in
}

RDEPENDS:${PN} += "python3-numpy"

RDEPENDS:${PN}-ptest += "\
    python3-matplotlib \
    python3-packaging \
    python3-pillow \
"

BBCLASSEXTEND = "native nativesdk"
