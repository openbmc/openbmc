#!/bin/bash
# Copyright 2021 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# shellcheck source=meta-google/recipes-google/networking/gbmc-net-common/gbmc-net-lib.sh
source /usr/share/gbmc-net-lib.sh || exit

# List of options the script accepts. Trailing column means that the option
# requires an argument.
ARGUMENT_LIST=(
    "help"
    "product-id:"
    "product-name:"
    "host-mac:"
    "host-mac-idx:"
    "bind-device:"
    "dev-mac:"
    "dev-type:"
    "gadget-dir-name:"
    "iface-name:"
    "iface-alias:"
    "no-bridge:"
    "link-up:"
    "network-config:"
)

print_usage() {
    cat <<HELP
$0 [OPTIONS] [stop|start]
    Create USB Gadget Configuration
        --product-id USB Product Id for the gadget.
        --product-name Product name string (en) for the gadget.
        --host-mac MAC address of the host part of the connection. Optional.
        --host-mac-idx Index into the gbmc-mac-config MAC list to use as the
                       host MAC, overrides --host-mac. Optional.
        --dev-mac MAC address of the device (gadget) part of the connection. Optional.
        --dev-type Type of gadget to instantiate. Default: "eem"
        --bind-device Name of the device to bind, as listed in /sys/class/udc/
        --gadget-dir-name Optional base name for gadget directory. Default: iface-name
        --iface-name name of the network interface.
        --iface-alias alias name of the network interface.
        --no-bridge don't bridge the usb link.
        --link-up Set to 0 to leave bringing the link up to systemd-networkd,
                  which does it once it is running from the generated network
                  config. NCM and ECM hosts only see carrier once the link is
                  up. Default: 1
        --network-config Set to 0 when the image installs the systemd-networkd
                  config of the link, instead of writing it at runtime.
                  Default: 1
        --help  Print this help and exit.
HELP
}

gadget_start() {
    # Always provide a basic network configuration
    local network="[Match]"$'\n'"Name=${IFACE_NAME}"$'\n'
    local link=
    if [[ -n $IFACE_ALIAS ]]; then
        link="[Match]"$'\n'"OriginalName=${IFACE_NAME}"$'\n\n'
        link+="[Link]"$'\n'"Alias=${IFACE_ALIAS}"$'\n'
    fi

    # Add the gbmcbr configuration if this is a relevant device
    if (( ID_VENDOR == 0x18d1 && ID_PRODUCT == 0x22b && NO_BRIDGE == 0 )); then
        network+="[Network]"$'\n'"Bridge=gbmcbr"$'\n'"[Bridge]"$'\n'"Cost=85"$'\n'
    fi

    # Add standard l2 bridge configuration if this is a relevant device
    if (( ID_VENDOR == 0x18d1 && ID_PRODUCT == 0x22c && NO_BRIDGE == 0 )); then
        network+="[Network]"$'\n'"Bridge=l2br"$'\n'"[Bridge]"$'\n'"Cost=85"$'\n'
    fi

    if (( NETWORK_CONFIG == 1 )); then
        gbmc_net_reload_queue_start
        local rc=0
        gbmc_net_write_if_changed "$network" \
            /run/systemd/network/+-bmc-"${IFACE_NAME}".network || rc=$?
        if (( rc == 2 )); then
            gbmc_net_reload_queue_end || true
            return 1
        fi
        rc=0
        gbmc_net_write_if_changed "$link" \
            /run/systemd/network/+-bmc-"${IFACE_NAME}".link || rc=$?
        if (( rc == 2 )); then
            gbmc_net_reload_queue_end || true
            return 1
        fi
        # Ignore any failures due to systemd being unavailable at boot
        gbmc_net_reload_queue_end || true
    fi

    local gadget_dir="${CONFIGFS_HOME}/usb_gadget/${GADGET_DIR_NAME}"
    mkdir -p "${gadget_dir}" || return
    echo "${ID_VENDOR}" >"${gadget_dir}/idVendor" || return
    echo "${ID_PRODUCT}" >"${gadget_dir}/idProduct" || return

    local str_en_dir="${gadget_dir}/strings/0x409"
    mkdir -p "${str_en_dir}" || return
    echo "${STR_EN_VENDOR}" >"${str_en_dir}/manufacturer" || return
    echo "${STR_EN_PRODUCT}" >"${str_en_dir}/product" || return

    local config_dir="${gadget_dir}/configs/c.1"
    mkdir -p "${config_dir}" || return
    echo 100 > "${config_dir}/MaxPower" || return
    mkdir -p "${config_dir}/strings/0x409" || return
    echo "${DEV_TYPE^^}" > "${config_dir}/strings/0x409/configuration" || return

    local func_dir="${gadget_dir}/functions/${DEV_TYPE}.${IFACE_NAME}"
    mkdir -p "${func_dir}" || return

    if [[ -n $HOST_MAC_ADDR ]]; then
        echo "${HOST_MAC_ADDR}" >"${func_dir}"/host_addr || return
    fi

    if [[ -n $DEV_MAC_ADDR ]]; then
        echo "${DEV_MAC_ADDR}" >"${func_dir}"/dev_addr || return
    fi

    # On kernel 5.12+, ifname must be set before linking into the config
    # and requires a %d pattern; only write it when that pattern will
    # resolve to IFACE_NAME directly (no lower indices missing).
    if [[ $IFACE_NAME =~ ^(.*[^0-9])(0|[1-9][0-9]*)$ ]]; then
        local pfx="${BASH_REMATCH[1]}" idx="${BASH_REMATCH[2]}" i=0
        while (( i < 10#$idx )) && [[ -e /sys/class/net/${pfx}${i} ]]; do
            (( ++i ))
        done
        if (( i == 10#$idx )) && [[ ! -e /sys/class/net/${IFACE_NAME} ]]; then
            echo "${pfx}%d" >"${func_dir}"/ifname 2>/dev/null || true
        fi
    fi

    ln -s "${func_dir}" "${config_dir}" || return

    echo "${BIND_DEVICE}" >"${gadget_dir}"/UDC || return
    # Try to reconfigure a few times in case we race with systemd-networkd
    local start=$SECONDS
    while (( SECONDS - start < 5 )); do
        local ifname
        ifname="$(<"${func_dir}"/ifname)" || return
        [ "${IFACE_NAME}" = "$ifname" ] && break
        ip link set dev "$ifname" down && \
            ip link set dev "$ifname" name "${IFACE_NAME}" && break
        sleep 1
    done
    if [[ -n $IFACE_ALIAS ]]; then
        ip link set dev "$IFACE_NAME" alias "$IFACE_ALIAS" || return
    fi

    if (( LINK_UP == 1 )); then
        ip link set dev "$IFACE_NAME" up || return
    fi
}

resolve_host_mac_idx() {
    [[ -n $HOST_MAC_IDX ]] || return 0
    local macs=()
    if [[ $HOST_MAC_IDX =~ ^[0-9]+$ ]] &&
            mapfile -t macs <"$MAC_LIST" &&
            [[ -n ${macs[HOST_MAC_IDX]-} ]]; then
        HOST_MAC_ADDR="${macs[HOST_MAC_IDX]}"
        echo "Using host MAC $HOST_MAC_ADDR from idx $HOST_MAC_IDX" >&2
    else
        echo "Failed to get host MAC for idx $HOST_MAC_IDX" >&2
    fi
}

gadget_stop() {
    local gadget_dir="${CONFIGFS_HOME}/usb_gadget/${GADGET_DIR_NAME}"
    rm -f "${gadget_dir}/configs/c.1/${DEV_TYPE}.${IFACE_NAME}"
    rmdir "${gadget_dir}/functions/${DEV_TYPE}.${IFACE_NAME}" \
      "${gadget_dir}/configs/c.1/strings/0x409" \
      "${gadget_dir}/configs/c.1" \
      "${gadget_dir}/strings/0x409" \
      "${gadget_dir}" || true

    if (( NETWORK_CONFIG == 1 )); then
        gbmc_net_rm_if_exists \
            /run/systemd/network/+-bmc-"${IFACE_NAME}".network \
            /run/systemd/network/+-bmc-"${IFACE_NAME}".link || true
    fi
}

opts="$(getopt \
    --longoptions "$(printf "%s," "${ARGUMENT_LIST[@]}")" \
    --name "$(basename "$0")" \
    --options "" \
    -- "$@"
)"

eval set -- "$opts"

CONFIGFS_HOME=${CONFIGFS_HOME:-/sys/kernel/config}
ID_VENDOR="0x18d1" # Google
ID_PRODUCT=""
STR_EN_VENDOR="Google"
STR_EN_PRODUCT=""
DEV_MAC_ADDR=""
DEV_TYPE="eem"
HOST_MAC_ADDR=""
HOST_MAC_IDX=""
MAC_LIST=${MAC_LIST:-/run/gbmc-mac-config/gbmc-mac-list}
BIND_DEVICE=""
ACTION="start"
GADGET_DIR_NAME=""
IFACE_NAME=""
NO_BRIDGE=0
LINK_UP=1
NETWORK_CONFIG=1
while [[ $# -gt 0 ]]; do
    case "$1" in
        --product-id)
            ID_PRODUCT=$2
            shift 2
            ;;
        --product-name)
            STR_EN_PRODUCT=$2
            shift 2
            ;;
        --host-mac)
            HOST_MAC_ADDR=$2
            shift 2
            ;;
        --host-mac-idx)
            HOST_MAC_IDX=$2
            shift 2
            ;;
        --dev-mac)
            DEV_MAC_ADDR=$2
            shift 2
            ;;
        --dev-type)
            DEV_TYPE=$2
            shift 2
            ;;
        --bind-device)
            BIND_DEVICE=$2
            shift 2
            ;;
        --gadget-dir-name)
            GADGET_DIR_NAME=$2
            shift 2
            ;;
        --iface-name)
            IFACE_NAME=$2
            shift 2
            ;;
        --iface-alias)
            IFACE_ALIAS=$2
            shift 2
            ;;
        --no-bridge)
            NO_BRIDGE=$2
            shift 2
            ;;
        --link-up)
            LINK_UP=$2
            shift 2
            ;;
        --network-config)
            NETWORK_CONFIG=$2
            shift 2
            ;;
        --help)
            print_usage
            exit 0
            ;;
        start)
            ACTION="start"
            shift 1
            break
            ;;
        stop)
            ACTION="stop"
            shift 1
            break
            ;;
        --)
            shift 1
            ;;
        *)
            break
            ;;
    esac
done

if [ -z "$GADGET_DIR_NAME" ]; then
    GADGET_DIR_NAME="$IFACE_NAME"
fi

validate_safe_string() {
    local name="$1"
    local val="$2"
    if [[ -n $val ]]; then
        if [[ ! "$val" =~ ^[a-zA-Z0-9._-]+$ ]]; then
            echo "Error: Invalid $name: '$val'. Only alphanumeric, _, and - are allowed." >&2
            exit 1
        fi
    fi
}

validate_safe_string "iface-name" "$IFACE_NAME"
validate_safe_string "gadget-dir-name" "$GADGET_DIR_NAME"
validate_safe_string "dev-type" "$DEV_TYPE"

if [[ $LINK_UP != [01] ]]; then
    echo "Error: Invalid link-up: '$LINK_UP'. Must be 0 or 1." >&2
    exit 1
fi

if [[ $NETWORK_CONFIG != [01] ]]; then
    echo "Error: Invalid network-config: '$NETWORK_CONFIG'. Must be 0 or 1." >&2
    exit 1
fi

lock_file="${USB_NETWORK_LOCK:-/run/usb_network.lock}"
if [[ ! -w $(dirname "$lock_file") ]]; then
    lock_file="${CONFIGFS_HOME}/.usb_network.lock"
fi
exec {lock_fd}>"$lock_file" || exit
flock "$lock_fd" || exit

if [[ $ACTION == "stop" ]]; then
    gadget_stop
else
    if [ -z "$ID_PRODUCT" ]; then
        echo "Product ID is missing" >&2
        exit 1
    fi

    if [ -z "$IFACE_NAME" ]; then
        echo "Interface name is missing" >&2
        exit 1
    fi

    if [ -z "$BIND_DEVICE" ]; then
        echo "Bind device is missing" >&2
        exit 1
    fi

    resolve_host_mac_idx

    rc=0
    gadget_start || rc=$?
    (( rc == 0 )) || gadget_stop || true
    exit $rc
fi
