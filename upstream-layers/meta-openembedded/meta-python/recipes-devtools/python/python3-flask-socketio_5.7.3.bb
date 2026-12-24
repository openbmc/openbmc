SUMMARY = "Socket.IO integration for Flask applications"
HOMEPAGE = "https://github.com/miguelgrinberg/Flask-SocketIO/"
SECTION = "devel/python"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=38cc21254909604298ce763a6e4440a0"

inherit pypi python_setuptools_build_meta

SRC_URI[sha256sum] = "0cc9da2eb48363acd9084a7a87343db7e7093e51a79d57c6b6d9ad99b55a22a7"

RDEPENDS:${PN} += "\
    python3-flask \
    python3-socketio \
    "
