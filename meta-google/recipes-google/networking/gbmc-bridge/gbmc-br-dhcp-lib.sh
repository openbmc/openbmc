#!/bin/bash
# Copyright 2024 Google LLC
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

[ -n "${gbmc_br_dhcp_lib_init-}" ] && return

# Safely flush writes and remount RWFS read-only before status signaling or reboot/powercycle.
gbmc_br_dhcp_rwfs_sync_ro() {
  sync
  mount -o remount,ro / 2>/dev/null || true
  mount -o remount,ro /run/initramfs/rw 2>/dev/null || true
}

# Global netboot trip ID parsed from installer upgrade metadata.
GBMC_TRIP_ID=""

# Fetch and cache the installer netboot trip ID into GBMC_TRIP_ID if present.
gbmc_fetch_trip_id() {
  [ -n "${GBMC_TRIP_ID-}" ] && return 0
  local trip_id_regex="/Installer/TRIP/ID/(.*)$"
  if declare -F gbmc_upgrade_metadata_first_match &>/dev/null; then
    local matched_line
    matched_line=$(gbmc_upgrade_metadata_first_match "${trip_id_regex}")
    if [[ -n "${matched_line}" && "${matched_line}" =~ ${trip_id_regex} ]]; then
      export GBMC_TRIP_ID="${BASH_REMATCH[1]}"
      return 0
    fi
  fi
  return 0
}

# Remember whether /run/initramfs/rwfs-purged was observed in this process so
# callers after 53-clear-purge-rwfs.sh removes it still see a no-trip-ID purge
# as done.
GBMC_RWFS_PURGE_SEEN=""

# Returns 0 if RWFS has been purged for the current netboot trip ID, 1 otherwise.
gbmc_rwfs_purge_done() {
  gbmc_fetch_trip_id || true
  if [ -n "${GBMC_TRIP_ID-}" ]; then
    if [ -r "/var/google/rwfs-purged" ] && [ "$(< /var/google/rwfs-purged)" = "$GBMC_TRIP_ID" ]; then
      return 0
    fi
    if [ -r "/run/initramfs/rwfs-purged" ] && [ "$(< /run/initramfs/rwfs-purged)" = "$GBMC_TRIP_ID" ]; then
      return 0
    fi
    # External workflows (MAAF QuickErase, MachineDecom) and older images
    # place an empty do-rwfs-purge flag, so init leaves an empty
    # rwfs-purged marker after wiping the RWFS. That purge counts for this
    # trip: record the trip ID so 53-clear-purge-rwfs.sh persists it,
    # instead of purging again and costing another powercycle.
    if [ -e "/run/initramfs/rwfs-purged" ] && [ ! -s "/run/initramfs/rwfs-purged" ]; then
      echo -n "$GBMC_TRIP_ID" >/run/initramfs/rwfs-purged && return 0
    fi
    return 1
  fi

  if [ -e "/run/initramfs/rwfs-purged" ]; then
    GBMC_RWFS_PURGE_SEEN=1
    return 0
  fi
  [ -n "${GBMC_RWFS_PURGE_SEEN-}" ]
}

# Last non-zero return code seen by gbmc_br_dhcp_run_hooks. Checkpoint hooks
# (such as powercycle or reboot) inspect this to exit early when an earlier
# hook failed and no action is pending.
GBMC_BR_DHCP_HOOK_RC=0

# Run DHCP hooks in order, stashing any non-zero exit status in
# GBMC_BR_DHCP_HOOK_RC and continuing. Checkpoint hooks may exit early or
# trigger a pending action.
gbmc_br_dhcp_run_hooks() {
  local -n hookvar="$1"
  shift
  GBMC_BR_DHCP_HOOK_RC=0
  local hook
  for hook in "${hookvar[@]}"; do
    local hook_rc=0
    "$hook" "$@" || hook_rc=$?
    if (( hook_rc != 0 )); then
      GBMC_BR_DHCP_HOOK_RC=$hook_rc
    fi
  done
  return "$GBMC_BR_DHCP_HOOK_RC"
}

gbmc_br_dhcp_lib_init=1
