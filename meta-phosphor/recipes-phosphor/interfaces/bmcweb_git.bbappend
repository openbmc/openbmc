FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

# BEGIN STWCX lf-obmc-patch (managed - safe to delete)
STWCX_PATCH_FILES = " \
    file://0001-http2-fix-heap-use-after-free-from-re-entrant-memSen.patch \
"

SRC_URI:append = " ${STWCX_PATCH_FILES}"
# END STWCX lf-obmc-patch
