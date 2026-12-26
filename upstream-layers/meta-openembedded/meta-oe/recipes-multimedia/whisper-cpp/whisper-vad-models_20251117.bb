SUMMARY = "Silero VAD models in ggml format for whisper.cpp"
DESCRIPTION = "WHISPER_VAD_MODELS selects the models to fetch; each becomes a \
whisper-vad-model-<name> package."
HOMEPAGE = "https://huggingface.co/ggml-org/whisper-vad"
SECTION = "multimedia"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

WHISPER_VAD_MODELS ?= "silero-v6.2.0"
WHISPER_VAD_MODELS_REV = "9ffd54a1e1ee413ddf265af9913beaf518d1639b"

def whisper_vad_models_src_uri(d):
    rev = d.getVar('WHISPER_VAD_MODELS_REV')
    uri = 'https://huggingface.co/ggml-org/whisper-vad/resolve/%s/ggml-%s.bin;name=%s;downloadfilename=whisper-vad-models-%s-ggml-%s.bin'
    return ' '.join(uri % (rev, m, m, rev, m) for m in d.getVar('WHISPER_VAD_MODELS').split())

SRC_URI = "${@whisper_vad_models_src_uri(d)}"

SRC_URI[silero-v5.1.2.sha256sum] = "29940d98d42b91fbd05ce489f3ecf7c72f0a42f027e4875919a28fb4c04ea2cf"
SRC_URI[silero-v6.2.0.sha256sum] = "2aa269b785eeb53a82983a20501ddf7c1d9c48e33ab63a41391ac6c9f7fb6987"

S = "${UNPACKDIR}"

inherit allarch

python () {
    pn = d.getVar('PN')
    pkgs = []
    for m in d.getVar('WHISPER_VAD_MODELS').split():
        if not d.getVarFlag('SRC_URI', m + '.sha256sum'):
            raise bb.parse.SkipRecipe("unknown model '%s' in WHISPER_VAD_MODELS" % m)
        pkg = 'whisper-vad-model-' + legitimize_package_name(m)
        pkgs.append(pkg)
        d.setVar('FILES:' + pkg, '${datadir}/whisper-models/ggml-%s.bin' % m)
    d.setVar('PACKAGES', ' '.join(pkgs + [pn]))
    d.setVar('RDEPENDS:' + pn, ' '.join(pkgs))
}

do_configure[noexec] = True
do_compile[noexec] = True

do_install() {
    for m in ${WHISPER_VAD_MODELS}; do
        install -Dm 0644 ${UNPACKDIR}/whisper-vad-models-${WHISPER_VAD_MODELS_REV}-ggml-$m.bin \
            ${D}${datadir}/whisper-models/ggml-$m.bin
    done
}

FILES:${PN} = ""
ALLOW_EMPTY:${PN} = True
