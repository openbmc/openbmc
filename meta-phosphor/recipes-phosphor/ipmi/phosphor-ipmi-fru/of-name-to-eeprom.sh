#!/bin/bash -eu
[ -n "${OF_NAME+1}" ] || exit 0
path="$(grep -xl "$OF_NAME" /sys/bus/i2c/devices/*/of_node/name)"
eeprom="${path%/of_node/name}/eeprom"
mkdir -p "$(dirname "$2")"
printf 'SYSFS_PATH=%s\n' "$eeprom" > "$2"
