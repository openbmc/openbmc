# Baliisland Image configuration.

# Baliisland platform services
OBMC_IMAGE_EXTRA_INSTALL:append = " \
    plat-svc \
"

OBMC_IMAGE_EXTRA_INSTALL:append = " \
    phosphor-gpio-monitor \
"

# Enable physical power button handling on Baliisland:
# obmc-phosphor-buttons-signals monitors the PWR_BTN_L-I GPIO and emits
# D-Bus button events, and obmc-phosphor-buttons-handler acts on them
# to trigger host power transitions.
OBMC_IMAGE_EXTRA_INSTALL:append = " \
    obmc-phosphor-buttons-handler \
    obmc-phosphor-buttons-signals \
"
