SUMMARY = "LLM inference in C/C++"
DESCRIPTION = "llama.cpp runs large language models in GGUF format on the \
ggml tensor library, with command line tools and an HTTP server."
HOMEPAGE = "https://github.com/ggml-org/llama.cpp"
SECTION = "libs"
LICENSE = "MIT AND BSD-2-Clause AND Unlicense AND LicenseRef-PD"
LIC_FILES_CHKSUM = " \
    file://LICENSE;md5=223b26b3c1143120c87e2b13111d3e99 \
    file://vendor/hash/xxhash/LICENSE;md5=13be6b481ff5616f77dda971191bb29b \
    file://vendor/hash/sha256/LICENSE;md5=9023e9d96f2f04557d35e682b39ffd60 \
    file://vendor/sheredom/subprocess.h;beginline=6;endline=31;md5=2f28eeefd99ea31587161405acf5ecef \
"

DEPENDS = "ggml"

SRCREV = "1579b02545274244eb159d204218d8dfab37baf0"
SRC_URI = "git://github.com/ggml-org/llama.cpp.git;protocol=https;branch=master;tag=v${PV}"

inherit cmake

EXTRA_OECMAKE = " \
    -DBUILD_SHARED_LIBS=ON \
    -DLLAMA_USE_SYSTEM_GGML=ON \
    -DLLAMA_BUILD_IS_DEV=OFF \
    -DLLAMA_BUILD_TESTS=OFF \
    -DLLAMA_BUILD_EXAMPLES=OFF \
    -DLLAMA_USE_PREBUILT_UI=OFF \
    -DCMAKE_UNITY_BUILD_RELOCATABLE=ON \
"

PACKAGECONFIG ??= "openssl"
PACKAGECONFIG[openssl] = "-DLLAMA_OPENSSL=ON,-DLLAMA_OPENSSL=OFF,openssl"

PACKAGES =+ "${PN}-cli ${PN}-server ${PN}-tools ${PN}-impl"

FILES:${PN}-cli = "${bindir}/llama ${bindir}/llama-cli ${bindir}/llama-completion ${bindir}/llama-mtmd-cli"
FILES:${PN}-server = "${bindir}/llama-server"
FILES:${PN}-tools = "${bindir}/llama-*"
FILES:${PN}-impl = "${libdir}/libllama-*-impl.so"

DEBIAN_NOAUTONAME:${PN}-cli = True
DEBIAN_NOAUTONAME:${PN}-server = True
DEBIAN_NOAUTONAME:${PN}-tools = True
DEBIAN_NOAUTONAME:${PN}-impl = True
