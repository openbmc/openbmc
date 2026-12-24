SUMMARY = "Tensor library for machine learning"
DESCRIPTION = "ggml is a C tensor library for machine learning inference. \
It is the compute backend of whisper.cpp and llama.cpp."
HOMEPAGE = "https://github.com/ggml-org/ggml"
SECTION = "libs"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=223b26b3c1143120c87e2b13111d3e99"

SRCREV = "4b326040f9303c302abf1ab9703261be2286b167"
SRC_URI = "git://github.com/ggml-org/ggml.git;protocol=https;branch=master;tag=v${PV}"

inherit cmake

EXTRA_OECMAKE = " \
    -DBUILD_SHARED_LIBS=ON \
    -DGGML_NATIVE=OFF \
    -DGGML_BUILD_TESTS=OFF \
    -DGGML_BUILD_EXAMPLES=OFF \
"
