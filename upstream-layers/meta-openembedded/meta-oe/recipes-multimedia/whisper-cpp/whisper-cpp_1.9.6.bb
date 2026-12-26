SUMMARY = "Speech recognition with OpenAI's Whisper model in C/C++"
DESCRIPTION = "whisper.cpp runs OpenAI's Whisper speech-to-text model on \
the ggml tensor library, with no Python at runtime."
HOMEPAGE = "https://github.com/ggml-org/whisper.cpp"
SECTION = "multimedia"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=223b26b3c1143120c87e2b13111d3e99"

DEPENDS = "ggml"

SRCREV = "96ec4d9823e9d0211944172da35f9f29134af990"
SRC_URI = "git://github.com/ggml-org/whisper.cpp.git;protocol=https;branch=master;tag=v${PV} \
           file://0001-cmake-add-option-to-disable-building-talk-llama.patch \
           file://run-ptest \
           "

inherit cmake ptest

EXTRA_OECMAKE = " \
    -DBUILD_SHARED_LIBS=ON \
    -DWHISPER_USE_SYSTEM_GGML=ON \
    -DWHISPER_BUILD_IS_DEV=OFF \
    -DWHISPER_BUILD_TESTS=${@'ON' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else 'OFF'} \
"

PACKAGECONFIG[ffmpeg] = "-DWHISPER_COMMON_FFMPEG=ON,-DWHISPER_COMMON_FFMPEG=OFF,ffmpeg"
PACKAGECONFIG[sdl2] = "-DWHISPER_SDL2=ON -DWHISPER_BUILD_TALK_LLAMA=OFF,-DWHISPER_SDL2=OFF,virtual/libsdl2"

do_configure:prepend() {
    sed -i 's|\${PROJECT_SOURCE_DIR}/|${PTEST_PATH}/|' ${S}/tests/CMakeLists.txt
}

do_install_ptest() {
    install -d ${D}${PTEST_PATH}/tests ${D}${PTEST_PATH}/models ${D}${PTEST_PATH}/samples
    for t in test-common-utf8 test-whisper-buffer-loader test-whisper-zero-samples \
             test-whisper-lang-detect-abort test-vad test-parakeet; do
        install -m 0755 ${B}/bin/$t ${D}${PTEST_PATH}/tests/
    done
    for m in ggml-tiny ggml-parakeet-tdt ggml-parakeet-tdt-bad-nfft0 silero-v6.2.0-ggml; do
        install -m 0644 ${S}/models/for-tests-$m.bin ${D}${PTEST_PATH}/models/
    done
    install -m 0644 ${S}/samples/jfk.wav ${D}${PTEST_PATH}/samples/
}

PACKAGES =+ "${PN}-cli ${PN}-server ${PN}-tools ${PN}-parakeet ${PN}-stream"

RRECOMMENDS:${PN}-cli = "whisper-models"
RRECOMMENDS:${PN}-stream = "whisper-models"

FILES:${PN}-cli = "${bindir}/whisper-cli ${bindir}/whisper-vad-speech-segments"
FILES:${PN}-server = "${bindir}/whisper-server"
FILES:${PN}-tools = "${bindir}/whisper-bench ${bindir}/whisper-quantize"
FILES:${PN}-parakeet = "${bindir}/parakeet-* ${libdir}/libparakeet${SOLIBS}"
FILES:${PN}-stream = "${bindir}/whisper-stream ${bindir}/whisper-command ${bindir}/whisper-lsp"

DEBIAN_NOAUTONAME:${PN}-cli = True
DEBIAN_NOAUTONAME:${PN}-server = True
DEBIAN_NOAUTONAME:${PN}-tools = True
DEBIAN_NOAUTONAME:${PN}-parakeet = True
DEBIAN_NOAUTONAME:${PN}-stream = True

RDEPENDS:${PN}-ptest += "${PN}-cli"
