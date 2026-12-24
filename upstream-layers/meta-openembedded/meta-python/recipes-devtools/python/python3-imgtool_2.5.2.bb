SUMMARY = "MCUboot's image signing and key management tool"

LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://imgtool/main.py;beginline=3;endline=18;md5=0645fb61e2f961a110302fbfdb227446"

SRC_URI[sha256sum] = "887c869f9c24376c63a7c3c64f553c3d0fb69fba5684274fc26d87e40363ec74"

inherit pypi setuptools3

RDEPENDS:${PN} = "python3-cbor2 python3-click python3-cryptography python3-intelhex python3-pyyaml"

BBCLASSEXTEND = "native nativesdk"
