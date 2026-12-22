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

# A list of functions which get executed for each bound DHCP lease.
# These are configured by the files included below.
# Shellcheck does not understand how this gets referenced
# shellcheck disable=SC2034
GBMC_BR_DHCP_HOOKS=()

# A dict of outstanding items that should prevent DHCP completion
declare -A GBMC_BR_DHCP_OUTSTANDING=()

# SC can't find this path during repotest
# shellcheck disable=SC1091
source /usr/share/network/lib.sh || exit
# SC can't find this path during repotest
# shellcheck disable=SC1091
source /usr/share/gbmc-br-lib.sh || exit
# SC can't find this path during repotest
# shellcheck disable=SC1091
source /usr/share/gbmc-br-dhcp-lib.sh || exit

# Load configurations from a known location in the filesystem to populate
# hooks that are executed after each event.
gbmc_br_source_dir /usr/share/gbmc-br-dhcp || exit

if [ "$1" = bound ]; then
  # We don't want to allow 2 simultaneous sessions. Check for a pidfile
  PID_FILE=/run/gbmc-br-dhcp.pid
  exec {PID_FD}<>$PID_FILE
  # If we can't acquire the lock we already have a successful DHCP process in the works
  flock -xn $PID_FD || exit 0

  gbmc_br_exit() {
    local ret=$?
    if (( ret != 0 )); then
      rm -f "$PID_FILE"
      # Always close out the umbrella netboot state on error exit unless
      # netboot itself was the last state emitted with FAIL. Include the first
      # recorded failure so /run/dhcp_status retains the root cause.
      if [[ "${NETBOOT_STATUS_STATE-}" != "netboot" || "${NETBOOT_STATUS_CODE-}" != "FAIL" ]]; then
        local msg="DHCP failed with exit code $ret"
        if [[ -n "${NETBOOT_STATUS_FIRST_FAIL-}" ]]; then
          msg+=" (${NETBOOT_STATUS_FIRST_FAIL//\"/})"
        fi
        update_netboot_status "netboot" "$msg" "FAIL"
      fi
    else
      touch /run/netboot_done
      # Don't let other DHCP processes start by hogging the pidfile indefinitely
      # on successful termination.
      sleep infinity
    fi
  }
  trap 'gbmc_br_exit' EXIT
  echo "$$" >&$PID_FD

  update_netboot_status "netboot" "BMC netboot started" "START"
  # Variable is from the environment via udhcpc6
  # shellcheck disable=SC2154
  if [ -z "${bootfile_url}" ]; then
    # for ipv4 bootfile_url is bootfile
    bootfile_url="${bootfile}"
  fi
  # shellcheck disable=SC2154
  update_netboot_status "dhcp" "Received dhcp response from ${interface}, ${ipv4} ${ipv6} ${hostname} ${fqdn} ${bootfile_url}" "START"
  if [[ "$interface" != "l2br" ]]; then
    # Check for our multi-IP DHCP patch and emit messages about support
    # we want to support both since the patch resides in a different layer
    if [[ -n "${ipv6_0-}" ]]; then
      update_netboot_status "dhcp" "Multi-IP is supported" "ONGOING"
    else
      update_netboot_status "dhcp" "Multi-IP not supported" "ONGOING"
      ipv6_0="$ipv6"
    fi

    ipv6s=()
    for (( i=0;; ++i )); do
      declare -n ip="ipv6_$i"
      [[ -z "${ip-}" ]] && break

      pfx_bytes=()
      ip_to_bytes pfx_bytes "$ip"

      # Ensure we are a BMC and have a suffix nibble, the 0th index is reserved
      # Alternatively, we may also have received a /64 for the OOB address
      if (( pfx_bytes[8] != 0xfd || (pfx_bytes[9] & 0xf) == 0 )) &&
         (( pfx_bytes[8] != 0 || pfx_bytes[9] != 0 )); then
        update_netboot_status "dhcp" "Invalid address prefix ${ip}" "ONGOING"
        continue
      fi

      # Ensure we don't have more than a /80 address
      for (( j = 10; j < 16; ++j )); do
        if (( pfx_bytes[j] != 0 )); then
          update_netboot_status "dhcp" "Invalid address ${ip}" "ONGOING"
          continue
        fi
      done

      ipv6s+=("$(ip_bytes_to_str pfx_bytes)")
    done
    if (( ${#ipv6s[@]} == 0 )); then
      update_netboot_status "dhcp" "No valid IPv6 Address" "FAIL"
      exit 1
    fi
    # IPs are sent with the primary IP address last, re-order for our list so that the primary is the first address
    ipv6s=("${ipv6s[-1]}" "${ipv6s[@]:0:${#ipv6s[@]}-1}")

    # Set only the transient hostname before hooks so logging uses the proper
    # name without writing RWFS before purge/recovery hooks run.
    persist_fqdn=
    if [ -n "${fqdn-}" ]; then
      persist_fqdn="$fqdn"
      update_netboot_status "dhcp_name" "Attempting to set transient hostname ${fqdn}" "START"
      if hostnamectl --transient set-hostname "$fqdn" || hostname "$fqdn"; then
        update_netboot_status "dhcp_name" "Successfully set transient hostname ${fqdn}" "SUCCESS"
      else
        update_netboot_status "dhcp_name" "Failed to set transient hostname ${fqdn}" "ONGOING"
      fi
    fi

    update_netboot_status "dhcp_ip" "Attempt to set ips to ${ipv6s[*]}" "START"
    if ! GBMC_AVOID_RWFS=1 gbmc_br_set_ip "${ipv6s[@]}"; then
      update_netboot_status "dhcp_ip" "Failed to set ips to ${ipv6s[*]}" "FAIL"
      exit 1
    fi
    update_netboot_status "dhcp_ip" "Successfully set ips to ${ipv6s[*]}" "SUCCESS"
    update_netboot_status "dhcp" "DHCP complete" "SUCCESS"
  else
    # skip ip/fqdn set as it is taken care of by networkd
    update_netboot_status "dhcp" "skip ip/fqdn settings" "SUCCESS"
  fi

  # Capture whether initramfs left an rwfs-purged marker before hooks run, as
  # 53-clear-purge-rwfs.sh removes it before later hooks and IP persistence.
  if [ -e "/run/initramfs/rwfs-purged" ]; then
    # shellcheck disable=SC2034
    GBMC_RWFS_PURGE_SEEN=1
  fi

  hook_rc=0
  gbmc_br_dhcp_run_hooks GBMC_BR_DHCP_HOOKS || hook_rc=$?
  if (( hook_rc != 0 )); then
    exit "$hook_rc"
  fi

  # If any of our hooks had expectations we should fail here
  if [ "${#GBMC_BR_DHCP_OUTSTANDING[@]}" -gt 0 ]; then
    update_netboot_status "netboot" "Outstanding DHCP hooks ${!GBMC_BR_DHCP_OUTSTANDING[*]}" "FAIL"
    exit 1
  fi

  # Persist hostname and primary IP to RWFS now that netboot hooks have completed.
  if [ -n "${persist_fqdn-}" ]; then
    if ! hostnamectl set-hostname "$persist_fqdn"; then
      update_netboot_status "netboot" "Failed to persist hostname ${persist_fqdn}" "FAIL"
      exit 1
    fi
  fi
  if [[ -n "${ipv6s[0]-}" ]]; then
    if ! gbmc_net_unmask_and_write /var/google/gbmc-br-ip "${ipv6s[0]}"; then
      update_netboot_status "netboot" "Failed to persist primary IP to /var/google/gbmc-br-ip" "FAIL"
      exit 1
    fi
  fi

  # Ensure that the installer knows we have completed processing DHCP by
  # running a service that reports completion
  echo 'Signaling dhcp done' >&2
  update_netboot_status "netboot" "BMC Netboot Complete" "SUCCESS"
  update-dhcp-status 'DONE' "Netboot finished"
fi
