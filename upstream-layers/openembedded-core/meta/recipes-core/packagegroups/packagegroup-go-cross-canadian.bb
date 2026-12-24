SUMMARY = "Host SDK package for Go cross canadian toolchain"
PN = "packagegroup-go-cross-canadian-${MACHINE}"

inherit cross-canadian packagegroup

PACKAGEGROUP_DISABLE_COMPLEMENTARY = True

GO = "go-cross-canadian-${TRANSLATED_TARGET_ARCH}"

RDEPENDS:${PN} = " \
    ${@oe.utils.all_multilib_tune_values(d, 'GO')} \
"
