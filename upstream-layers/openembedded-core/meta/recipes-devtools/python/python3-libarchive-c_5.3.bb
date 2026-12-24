SUMMARY = "Python interface to libarchive"
DESCRIPTION = "A Python interface to libarchive. It uses the standard ctypes module to \
    dynamically load and access the C library."
HOMEPAGE = "https://github.com/Changaco/python-libarchive-c"
LICENSE = "CC0-1.0"
LIC_FILES_CHKSUM = "file://LICENSE.md;md5=bcab380227a83bc147350b40a81e6ffc"

SRC_URI += "file://0001-fix-tests-for-libarchive-3.8.10.patch \
           file://0001-ffi-Insert-a-replacable-anchor-for-find_library.patch \
           file://run-ptest \
           file://0001-tests-test_entry.py-disable-digests-test.patch \
           file://0002-tests-test_rwx.py-do-not-expect-an-exception-when-ad.patch \
           "

inherit pypi setuptools3 ptest-python-pytest

SRC_URI[sha256sum] = "5ddb42f1a245c927e7686545da77159859d5d4c6d00163c59daff4df314dae82"

DEPENDS += "patchelf-native libarchive"
# Avoid using find_library API which needs ldconfig and ld/objdump
# https://docs.python.org/3/library/ctypes.html#ctypes-reference
#
do_configure:append() {
    sed -i -e "s|@@REPLACE_FIND_LIBRARY_API@@|'${libdir}/$(patchelf --print-soname ${STAGING_LIBDIR}/libarchive.so)'|" ${S}/libarchive/ffi.py
}

RDEPENDS:${PN} += "\
  libarchive \
  python3-ctypes \
  python3-mmap \
  python3-logging \
"

RDEPENDS:${PN}-ptest += " \
        locale-base-en-us \
"

BBCLASSEXTEND = "native"

do_install_ptest:append() {
    install -d ${D}${PTEST_PATH}/libarchive
    cp ${S}/libarchive/* ${D}${PTEST_PATH}/libarchive/
    cp ${S}/README.rst ${D}${PTEST_PATH}/README.rst
}
