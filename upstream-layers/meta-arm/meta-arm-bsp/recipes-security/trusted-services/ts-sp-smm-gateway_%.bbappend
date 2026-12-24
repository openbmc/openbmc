require ts-arm-platforms.inc

# Keep the MM region in sync with U-Boot and libts. The stored database
# excludes the authentication descriptor carried in the larger MM request.
EXTRA_OECMAKE:append:corstone1000 = " -DSMM_GATEWAY_MAX_UEFI_VARIABLES=60 \
    -DUEFI_MAX_VARIABLE_SIZE=8192 \
    -DMM_COMM_BUFFER_ADDRESS="0x00000000 0x81FFC000" \
    -DMM_COMM_BUFFER_PAGE_COUNT=4 \
    "

EXTRA_OECMAKE:append:fvp-base = " -DMM_COMM_BUFFER_ADDRESS="0x00000000 0x81000000" \
    -DMM_COMM_BUFFER_PAGE_COUNT="8" \
    "
