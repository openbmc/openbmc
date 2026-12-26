SUMMARY = "Bluetooth Stack for Apps, Emulation, Test and Experimentation"
HOMEPAGE = "https://github.com/google/bumble"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=7a775f1b11285b6abedd76748d176125"

SRC_URI[sha256sum] = "cea9fbd8b8a9ff78567bc4a97b35d54c72fcf10109476a24518d01394fbbd982"

inherit pypi python_setuptools_build_meta ptest-python-pytest

DEPENDS += "python3-wheel-native"

DEPENDS += "python3-setuptools-scm-native"

RDEPENDS:${PN} += "\
	libusb1 \
	python3-appdirs \
	python3-click \
	python3-cryptography \
	python3-grpcio \
	python3-humanize \
	python3-platformdirs \
	python3-prettytable \
	python3-prompt-toolkit \
	python3-protobuf \
	python3-pyee \
	python3-pyserial \
	python3-pyserial-asyncio \
	python3-pyusb \
	python3-websockets \
        python3-libusb1 \
	python3-statistics \
"
RDEPENDS:${PN}-ptest += "\
	python3-pytest-asyncio \
	python3-aiohttp \
"
# WARNING: We were unable to map the following python package/module
# runtime dependencies to the bitbake packages which include them:
#    libusb-package
#    pyee

do_install_ptest:append() {
    ln -sf ${PYTHON_SITEPACKAGES_DIR}/bumble/apps ${D}${PTEST_PATH}/apps
    ln -sf ${PYTHON_SITEPACKAGES_DIR}/bumble/tools ${D}${PTEST_PATH}/tools
    printf '[pytest]\nasyncio_mode = auto\npythonpath = .\n' > ${D}${PTEST_PATH}/pytest.ini
}
