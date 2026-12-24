SUMMARY = "Advanced Python Scheduler (APScheduler) is a Python library that lets you schedule your Python code to be executed later, either just once or periodically."
HOMEPAGE = "https://github.com/agronholm/apscheduler"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=f0e423eea5c91e7aa21bdb70184b3e53"

SRC_URI[sha256sum] = "057fc1520780346156f980dfb74e67ac37a447f09ae0502d0acf814b2d157ed8"

PYPI_PACKAGE_SDIST = "apscheduler"

inherit pypi python_setuptools_build_meta

DEPENDS += "python3-setuptools-scm-native"
