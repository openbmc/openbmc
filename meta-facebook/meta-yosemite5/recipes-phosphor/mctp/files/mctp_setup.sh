#!/bin/bash

dev="${1:-}"
mode="${2:-setup}"

get_mctp_iface_assigned_eid() {
    local iface="$1"
    mctp route show | \
        awk -v dev="$iface" '$0 ~ "dev "dev && $3 != "8" {print $3}' | head -n 1
}

is_eid_assigned() {
    busctl tree au.com.codeconstruct.MCTP1 | grep -q "/endpoints/$1"
}

get_cxl_mctp_iface() {
    local path bus

    path=$(busctl call xyz.openbmc_project.ObjectMapper \
        /xyz/openbmc_project/object_mapper xyz.openbmc_project.ObjectMapper \
        GetSubTreePaths sias /xyz/openbmc_project/inventory 0 1 \
        xyz.openbmc_project.Configuration.MCTPI2CTarget |
        grep -o '"[^"]*/CXL[^"/]*"' | tr -d '"' | head -n 1)
    [[ -n "$path" ]] || return 1

    bus=$(busctl get-property xyz.openbmc_project.EntityManager "$path" \
        xyz.openbmc_project.Configuration.MCTPI2CTarget Bus | awk '{print $2}')
    [[ "$bus" =~ ^[0-9]+$ ]] || return 1

    echo "mctpi2c${bus}"
}

setup_endpoint() {
    local devname="$1"
    local iface="$2"
    local physaddr="$3"
    local eid="$4"
    local cur_eid

    if [[ -z "$iface" || -z "$physaddr" || -z "$eid" ]]; then
        echo "Setup $devname: Failed (missing required parameters)" >&2
        return 1
    fi

    cur_eid=$(get_mctp_iface_assigned_eid "$iface")
    if [[ -n "$cur_eid" ]]; then
        echo "Setup $devname on $iface: Skipped (already assigned EID=$cur_eid)"
        return 0
    fi

    if is_eid_assigned "$eid"; then
        echo "Setup $devname on $iface: Failed (EID $eid in use)" >&2
        return 1
    fi

    if busctl call "au.com.codeconstruct.MCTP1" \
        "/au/com/codeconstruct/mctp1/interfaces/$iface" \
        "au.com.codeconstruct.MCTP.BusOwner1" \
        AssignEndpointStatic ayy 1 "$physaddr" "$eid"; then
        echo "Setup $devname on $iface (EID=$eid, Addr=$physaddr): Success"
        return 0
    else
        echo "Setup $devname on $iface (EID=$eid, Addr=$physaddr): Failed" >&2
        return 1
    fi
}

remove_endpoint() {
    local devname="$1"
    local iface="$2"
    local eid

    eid=$(get_mctp_iface_assigned_eid "$iface")

    if [[ -z "$eid" ]]; then
        echo "Remove $devname on $iface: no EID found" >&2
        return 1
    fi

    echo "Removing $devname on $iface (EID=$eid)..."

    if busctl call au.com.codeconstruct.MCTP1 \
        "/au/com/codeconstruct/mctp1/networks/1/endpoints/$eid" \
        au.com.codeconstruct.MCTP.Endpoint1 Remove ; then
        echo "Remove $devname on $iface: Success"
        return 0
    else
        echo "Remove $devname on $iface: Failed" >&2
        return 1
    fi
}

CXL_IFACE=$(get_cxl_mctp_iface)
if [[ $? -ne 0 || -z "$CXL_IFACE" ]]; then
    echo "get_cxl_mctp_iface failed or returned empty. Using default iface"
    CXL_IFACE="mctpi2c15"
fi

# Mapping table: "devname:iface:physaddr:eid"
declare -a endpoint_map=(
    "nic_mctp:mctpi2c4:0x32:10"
    "cxl_mctp:${CXL_IFACE}:0x32:20"
)

for entry in "${endpoint_map[@]}"; do
    IFS=":" read -r devname iface physaddr eid <<< "$entry"

    if [[ -n "$dev" && "$devname" != "$dev" ]]; then
        continue
    fi

    if [[ "$mode" == "remove" ]]; then
        remove_endpoint "$devname" "$iface"
    else
        setup_endpoint "$devname" "$iface" "$physaddr" "$eid"
    fi

    if [[ -n "$dev" ]]; then
        exit 0
    fi
done
