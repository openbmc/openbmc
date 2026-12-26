SUMMARY = "Whisper speech recognition models in ggml format"
DESCRIPTION = "OpenAI Whisper models in the ggml format used by whisper.cpp, \
pinned to one revision of the ggerganov/whisper.cpp Hugging Face repository. \
WHISPER_MODELS selects the models to fetch, by the names whisper.cpp's \
download-ggml-model.sh uses; each becomes a whisper-model-<name> package."
HOMEPAGE = "https://huggingface.co/ggerganov/whisper.cpp"
SECTION = "multimedia"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

WHISPER_MODELS ?= "tiny-q5_1"
WHISPER_MODELS_REV = "5359861c739e955e79d9a303bcbc70fb988958b1"

def whisper_models_src_uri(d):
    rev = d.getVar('WHISPER_MODELS_REV')
    uri = 'https://huggingface.co/ggerganov/whisper.cpp/resolve/%s/ggml-%s.bin;name=%s;downloadfilename=whisper-models-%s-ggml-%s.bin'
    return ' '.join(uri % (rev, m, m, rev, m) for m in d.getVar('WHISPER_MODELS').split())

SRC_URI = "${@whisper_models_src_uri(d)}"

SRC_URI[base.sha256sum] = "60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe"
SRC_URI[base-q5_1.sha256sum] = "422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898"
SRC_URI[base-q8_0.sha256sum] = "c577b9a86e7e048a0b7eada054f4dd79a56bbfa911fbdacf900ac5b567cbb7d9"
SRC_URI[base.en.sha256sum] = "a03779c86df3323075f5e796cb2ce5029f00ec8869eee3fdfb897afe36c6d002"
SRC_URI[base.en-q5_1.sha256sum] = "4baf70dd0d7c4247ba2b81fafd9c01005ac77c2f9ef064e00dcf195d0e2fdd2f"
SRC_URI[base.en-q8_0.sha256sum] = "a4d4a0768075e13cfd7e19df3ae2dbc4a68d37d36a7dad45e8410c9a34f8c87e"
SRC_URI[large-v1.sha256sum] = "7d99f41a10525d0206bddadd86760181fa920438b6b33237e3118ff6c83bb53d"
SRC_URI[large-v2.sha256sum] = "9a423fe4d40c82774b6af34115b8b935f34152246eb19e80e376071d3f999487"
SRC_URI[large-v2-q5_0.sha256sum] = "3a214837221e4530dbc1fe8d734f302af393eb30bd0ed046042ebf4baf70f6f2"
SRC_URI[large-v2-q8_0.sha256sum] = "fef54e6d898246a65c8285bfa83bd1807e27fadf54d5d4e81754c47634737e8c"
SRC_URI[large-v3.sha256sum] = "64d182b440b98d5203c4f9bd541544d84c605196c4f7b845dfa11fb23594d1e2"
SRC_URI[large-v3-q5_0.sha256sum] = "d75795ecff3f83b5faa89d1900604ad8c780abd5739fae406de19f23ecd98ad1"
SRC_URI[large-v3-turbo.sha256sum] = "1fc70f774d38eb169993ac391eea357ef47c88757ef72ee5943879b7e8e2bc69"
SRC_URI[large-v3-turbo-q5_0.sha256sum] = "394221709cd5ad1f40c46e6031ca61bce88931e6e088c188294c6d5a55ffa7e2"
SRC_URI[large-v3-turbo-q8_0.sha256sum] = "317eb69c11673c9de1e1f0d459b253999804ec71ac4c23c17ecf5fbe24e259a1"
SRC_URI[medium.sha256sum] = "6c14d5adee5f86394037b4e4e8b59f1673b6cee10e3cf0b11bbdbee79c156208"
SRC_URI[medium-q5_0.sha256sum] = "19fea4b380c3a618ec4723c3eef2eb785ffba0d0538cf43f8f235e7b3b34220f"
SRC_URI[medium-q8_0.sha256sum] = "42a1ffcbe4167d224232443396968db4d02d4e8e87e213d3ee2e03095dea6502"
SRC_URI[medium.en.sha256sum] = "cc37e93478338ec7700281a7ac30a10128929eb8f427dda2e865faa8f6da4356"
SRC_URI[medium.en-q5_0.sha256sum] = "76733e26ad8fe1c7a5bf7531a9d41917b2adc0f20f2e4f5531688a8c6cd88eb0"
SRC_URI[medium.en-q8_0.sha256sum] = "43fa2cd084de5a04399a896a9a7a786064e221365c01700cea4666005218f11c"
SRC_URI[small.sha256sum] = "1be3a9b2063867b937e64e2ec7483364a79917e157fa98c5d94b5c1fffea987b"
SRC_URI[small-q5_1.sha256sum] = "ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb"
SRC_URI[small-q8_0.sha256sum] = "49c8fb02b65e6049d5fa6c04f81f53b867b5ec9540406812c643f177317f779f"
SRC_URI[small.en.sha256sum] = "c6138d6d58ecc8322097e0f987c32f1be8bb0a18532a3f88f734d1bbf9c41e5d"
SRC_URI[small.en-q5_1.sha256sum] = "bfdff4894dcb76bbf647d56263ea2a96645423f1669176f4844a1bf8e478ad30"
SRC_URI[small.en-q8_0.sha256sum] = "67a179f608ea6114bd3fdb9060e762b588a3fb3bd00c4387971be4d177958067"
SRC_URI[tiny.sha256sum] = "be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21"
SRC_URI[tiny-q5_1.sha256sum] = "818710568da3ca15689e31a743197b520007872ff9576237bda97bd1b469c3d7"
SRC_URI[tiny-q8_0.sha256sum] = "c2085835d3f50733e2ff6e4b41ae8a2b8d8110461e18821b09a15c40c42d1cca"
SRC_URI[tiny.en.sha256sum] = "921e4cf8686fdd993dcd081a5da5b6c365bfde1162e72b08d75ac75289920b1f"
SRC_URI[tiny.en-q5_1.sha256sum] = "c77c5766f1cef09b6b7d47f21b546cbddd4157886b3b5d6d4f709e91e66c7c2b"
SRC_URI[tiny.en-q8_0.sha256sum] = "5bc2b3860aa151a4c6e7bb095e1fcce7cf12c7b020ca08dcec0c6d018bb7dd94"

S = "${UNPACKDIR}"

inherit allarch

python () {
    pn = d.getVar('PN')
    pkgs = []
    for m in d.getVar('WHISPER_MODELS').split():
        if not d.getVarFlag('SRC_URI', m + '.sha256sum'):
            raise bb.parse.SkipRecipe("unknown model '%s' in WHISPER_MODELS" % m)
        pkg = 'whisper-model-' + legitimize_package_name(m)
        pkgs.append(pkg)
        d.setVar('FILES:' + pkg, '${datadir}/whisper-models/ggml-%s.bin' % m)
    d.setVar('PACKAGES', ' '.join(pkgs + [pn]))
    d.setVar('RDEPENDS:' + pn, ' '.join(pkgs))
}

do_configure[noexec] = True
do_compile[noexec] = True

do_install() {
    for m in ${WHISPER_MODELS}; do
        install -Dm 0644 ${UNPACKDIR}/whisper-models-${WHISPER_MODELS_REV}-ggml-$m.bin \
            ${D}${datadir}/whisper-models/ggml-$m.bin
    done
}

FILES:${PN} = ""
ALLOW_EMPTY:${PN} = True
