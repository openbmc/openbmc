#!/bin/bash

set -euo pipefail

ENABLE_CONSOLE_FILE="/var/google/config-package/enable-bm-console.flag"
READ_ONLY_CONSOLE_FLAG="/run/readonly-console.flag"
BM_TARGET="gbmc-bare-metal-active@0.target"

function can_restore_from_service_result() {
    if [[ -z "${SERVICE_RESULT:-}" ]]; then
        return 0
    fi

    case "${SERVICE_RESULT}:${EXIT_STATUS:-}" in
        success:*|signal:TERM)
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}

function system_allows_restore() {
    local state
    state="$(systemctl is-system-running 2>/dev/null || true)"
    case "${state}" in
        running|degraded|starting)
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}

function bm_target_idle() {
    local active_state=""
    local job=""
    local line
    local out

    out="$(systemctl show -p ActiveState -p Job "${BM_TARGET}" 2>/dev/null)" || return 1
    while IFS= read -r line; do
        case "${line}" in
            ActiveState=*) active_state="${line#ActiveState=}" ;;
            Job=*) job="${line#Job=}" ;;
        esac
    done <<< "${out}"

    [[ "${active_state}" == "inactive" && ( -z "${job}" || "${job}" == "0" ) ]]
}

if [[ -f "${ENABLE_CONSOLE_FILE}" ]]; then
    exit 0
fi

if [[ "$#" -eq 0 ]]; then
    rm -f "${READ_ONLY_CONSOLE_FLAG}"

    # stop host console client will start the bmc console
    exec systemctl stop 'serial-to-host@*'
elif [[ "$#" -eq 1 && "$1" == "-r" ]]; then
    if ! can_restore_from_service_result; then
        exit 0
    fi
    if ! system_allows_restore; then
        exit 0
    fi
    if ! bm_target_idle; then
        exit 0
    fi

    # re-enable obmc console
    touch "${READ_ONLY_CONSOLE_FLAG}"

    # stop bmc console client will start the host console
    systemctl stop --no-block 'serial-to-bmc@*'
else
    echo "Usage: $0 [-r]" >&2
    exit 1
fi
