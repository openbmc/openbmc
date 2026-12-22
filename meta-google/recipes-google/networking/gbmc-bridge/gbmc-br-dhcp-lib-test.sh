#!/bin/bash
# shellcheck disable=SC2034
# shellcheck disable=SC2317
# shellcheck disable=SC2329
# Copyright 2026 Google LLC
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

cd "$(dirname "$0")" || exit
if [ -e ../gbmc-bridge.bb ]; then
  # shellcheck source=meta-google/recipes-google/test/test-sh/lib.sh
  source '../../test/test-sh/lib.sh'
  NET_LIB=../network-sh/lib.sh
  GBMC_NET_LIB=../gbmc-net-common/gbmc-net-lib.sh
else
  # shellcheck source=meta-google/recipes-google/test/test-sh/lib.sh
  source "$SYSROOT/usr/share/test/lib.sh"
  NET_LIB="$SYSROOT/usr/share/network/lib.sh"
  GBMC_NET_LIB="$SYSROOT/usr/share/gbmc-net-lib.sh"
fi

TEST_DIR="$(mktemp -d)"
trap 'rm -rf "$TEST_DIR"' EXIT

sed -e "s#/var/google/#$TEST_DIR/var/#g" \
    -e "s#/run/initramfs/#$TEST_DIR/run/#g" \
    gbmc-br-dhcp-lib.sh >"$TEST_DIR/gbmc-br-dhcp-lib.sh" || exit

reset_dhcp_lib() {
  unset gbmc_br_dhcp_lib_init
  unset -f gbmc_upgrade_metadata_first_match 2>/dev/null || true
  rm -rf "${TEST_DIR:?}/var" "${TEST_DIR:?}/run"
  mkdir -p "$TEST_DIR/var" "$TEST_DIR/run"
  # shellcheck source=/dev/null
  source "$TEST_DIR/gbmc-br-dhcp-lib.sh"
}

mock_trip_id() {
  local id="$1"
  eval "gbmc_upgrade_metadata_first_match() { printf '/Installer/TRIP/ID/%s\n' '$id'; }"
}

testTripIdMissingMarkers() {
  reset_dhcp_lib
  mock_trip_id "trip-123"
  expect_err 1 gbmc_rwfs_purge_done
}

testTripIdMatchesVarMarker() {
  reset_dhcp_lib
  mock_trip_id "trip-123"
  printf 'trip-123' >"$TEST_DIR/var/rwfs-purged"
  gbmc_rwfs_purge_done || fail
}

testTripIdMatchesRunMarker() {
  reset_dhcp_lib
  mock_trip_id "trip-123"
  printf 'trip-123' >"$TEST_DIR/run/rwfs-purged"
  gbmc_rwfs_purge_done || fail
}

testTripIdMismatchIgnoresSeenCache() {
  reset_dhcp_lib
  mock_trip_id "trip-new"
  printf 'trip-old' >"$TEST_DIR/run/rwfs-purged"
  GBMC_RWFS_PURGE_SEEN=1
  expect_err 1 gbmc_rwfs_purge_done
}

testTripIdClaimsEmptyRunMarker() {
  reset_dhcp_lib
  mock_trip_id "trip-123"
  : >"$TEST_DIR/run/rwfs-purged"
  gbmc_rwfs_purge_done || fail
  expect_streq "$(< "$TEST_DIR/run/rwfs-purged")" "trip-123"
}

testNoTripIdMissingMarker() {
  reset_dhcp_lib
  expect_err 1 gbmc_rwfs_purge_done
}

testNoTripIdPreservedAfterMarkerRemoved() {
  reset_dhcp_lib
  : >"$TEST_DIR/run/rwfs-purged"
  gbmc_rwfs_purge_done || fail
  # Simulate 53-clear-purge-rwfs.sh deleting the empty marker before later
  # hooks and post-hook primary IP persistence run.
  rm -f "$TEST_DIR/run/rwfs-purged"
  gbmc_rwfs_purge_done || fail
}

testNoTripIdPreservedFromPreHookSeenFlag() {
  reset_dhcp_lib
  # Simulate gbmc-br-dhcp.sh setting GBMC_RWFS_PURGE_SEEN before hooks when
  # 49-purge-rwfs.sh does not call gbmc_rwfs_purge_done and
  # 53-clear-purge-rwfs.sh removes /run/initramfs/rwfs-purged.
  GBMC_RWFS_PURGE_SEEN=1
  gbmc_rwfs_purge_done || fail
}

testDhcpRunHooksAllSucceed() {
  reset_dhcp_lib
  local calls=()
  hook_one() { calls+=("one:$*"); }
  hook_two() { calls+=("two:$*"); }
  local hooks=(hook_one hook_two)
  gbmc_br_dhcp_run_hooks hooks arg1 arg2 || fail
  expect_streq "${calls[*]}" "one:arg1 arg2 two:arg1 arg2"
}

testDhcpRunHooksContinuesAndStashesError() {
  reset_dhcp_lib
  local calls=()
  local seen_rc=()
  hook_first() { calls+=("first"); seen_rc+=("$GBMC_BR_DHCP_HOOK_RC"); }
  hook_fail() { calls+=("fail"); return 42; }
  hook_after() { calls+=("after"); seen_rc+=("$GBMC_BR_DHCP_HOOK_RC"); }
  local hooks=(hook_first hook_fail hook_after)
  expect_err 42 gbmc_br_dhcp_run_hooks hooks
  expect_streq "${calls[*]}" "first fail after"
  expect_streq "${seen_rc[*]}" "0 42"
  expect_numeq "$GBMC_BR_DHCP_HOOK_RC" 42
}

source_reset_hooks() {
  local upgrade_reboot="${1:-0}"
  local coordinated="${2:-false}"
  sed -e "s/@UPGRADE_REBOOT@/$upgrade_reboot/g" \
      -e "s/@COORDINATED_POWERCYCLE@/$coordinated/g" \
      50-gbmc-psu-hardreset.sh.in >"$TEST_DIR/50-gbmc-psu-hardreset.sh" || exit
  unset gbmc_psu_hardreset gbmc_reboot
  GBMC_BR_DHCP_HOOKS=()
  # shellcheck source=/dev/null
  source "$TEST_DIR/50-gbmc-psu-hardreset.sh"
  # shellcheck source=/dev/null
  source ./51-gbmc-reboot.sh
}

testResetCheckpointExitsEarlyOnFailure() {
  reset_dhcp_lib
  local trace="$TEST_DIR/trace"
  : >"$trace"
  local rc=0
  (
    source_reset_hooks 0 false
    update_netboot_status() { echo "status:$1:$3" >>"$trace"; }
    hook_fail() { echo "fail" >>"$trace"; return 17; }
    hook_tail() { echo "tail" >>"$trace"; }
    hooks=(hook_fail gbmc_psu_hardreset_hook gbmc_reboot_hook hook_tail)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 17
  expect_streq "$(tr '\n' ' ' <"$trace")" "fail status:pwr_check:START status:pwr_check:FAIL "
}

testResetCheckpointTriggersPendingRebootAfterFailure() {
  reset_dhcp_lib
  local trace="$TEST_DIR/trace"
  : >"$trace"
  local rc=0
  (
    source_reset_hooks 0 false
    update_netboot_status() { :; }
    gbmc_br_dhcp_rwfs_sync_ro() { echo "remount-ro" >>"$trace"; }
    sync() { echo "sync" >>"$trace"; }
    systemctl() { echo "systemctl:$*" >>"$trace"; }
    hook_upgrade() { echo "upgrade" >>"$trace"; gbmc_reboot_needed=1; }
    hook_fail() { echo "fail" >>"$trace"; return 1; }
    hook_tail() { echo "tail" >>"$trace"; }
    hooks=(hook_upgrade hook_fail gbmc_psu_hardreset_hook gbmc_reboot_hook hook_tail)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 0
  expect_streq "$(tr '\n' ' ' <"$trace")" "upgrade fail systemctl:reboot "
}

testResetCheckpointTriggersPendingHardresetAfterFailure() {
  reset_dhcp_lib
  local trace="$TEST_DIR/trace"
  : >"$trace"
  local rc=0
  (
    source_reset_hooks 1 false
    interface=gbmcbr
    update_netboot_status() { :; }
    gbmc_br_dhcp_rwfs_sync_ro() { echo "remount-ro" >>"$trace"; }
    sync() { echo "sync" >>"$trace"; }
    systemctl() { echo "systemctl:$*" >>"$trace"; }
    hook_upgrade() { echo "upgrade" >>"$trace"; gbmc_reboot_needed=1; }
    hook_fail() { echo "fail" >>"$trace"; return 1; }
    hook_tail() { echo "tail" >>"$trace"; }
    hooks=(hook_upgrade hook_fail gbmc_psu_hardreset_hook gbmc_reboot_hook hook_tail)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 0
  expect_streq "$(tr '\n' ' ' <"$trace")" "upgrade fail sync systemctl:start gbmc-psu-hardreset.target "
}

testResetCheckpointFailedHardresetDoesNotFallThroughToReboot() {
  reset_dhcp_lib
  local trace="$TEST_DIR/trace"
  : >"$trace"
  local rc=0
  (
    source_reset_hooks 0 false
    interface=gbmcbr
    update_netboot_status() { echo "status:$1:$3" >>"$trace"; }
    gbmc_br_dhcp_rwfs_sync_ro() { echo "remount-ro" >>"$trace"; }
    sync() { echo "sync" >>"$trace"; }
    systemctl() { echo "systemctl-fail" >>"$trace"; return 23; }
    reboot() { echo "reboot" >>"$trace"; }
    hook_set() { gbmc_psu_hardreset_needed=1; gbmc_reboot_needed=1; return 1; }
    hooks=(hook_set gbmc_psu_hardreset_hook gbmc_reboot_hook)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 23
  expect_streq "$(tr '\n' ' ' <"$trace")" \
    "status:pwr_check:START status:pwr_check:SUCCESS sync status:pwr_req:START status:pwr_req:SUCCESS systemctl-fail status:pwr_req:FAIL "

  # Coordinated powercycle failure also closes pwr_req with FAIL and exits
  : >"$trace"
  rc=0
  (
    source_reset_hooks 0 true
    interface=gbmcbr
    update_netboot_status() { echo "status:$1:$3" >>"$trace"; }
    gbmc_br_dhcp_rwfs_sync_ro() { echo "remount-ro" >>"$trace"; }
    sync() { echo "sync" >>"$trace"; }
    update-dhcp-status() { echo "dhcp-status-fail" >>"$trace"; return 24; }
    hook_set() { gbmc_psu_hardreset_needed=1; gbmc_reboot_needed=1; }
    hooks=(hook_set gbmc_psu_hardreset_hook gbmc_reboot_hook)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 24
  expect_streq "$(tr '\n' ' ' <"$trace")" \
    "status:pwr_check:START status:pwr_check:SUCCESS sync status:pwr_req:START status:pwr_req:SUCCESS dhcp-status-fail status:pwr_req:FAIL "
}

testResetCheckpointTriggersCoordinatedPowercycleWithHookRc() {
  reset_dhcp_lib
  local trace="$TEST_DIR/trace"
  : >"$trace"
  local rc=0
  (
    source_reset_hooks 1 true
    interface=gbmcbr
    update_netboot_status() { :; }
    gbmc_br_dhcp_rwfs_sync_ro() { echo "remount-ro" >>"$trace"; }
    sync() { echo "sync" >>"$trace"; }
    update-dhcp-status() { echo "dhcp-status:$1:$2" >>"$trace"; }
    hook_upgrade() { echo "upgrade" >>"$trace"; gbmc_reboot_needed=1; }
    hook_fail() { echo "fail" >>"$trace"; return 9; }
    hook_tail() { echo "tail" >>"$trace"; }
    hooks=(hook_upgrade hook_fail gbmc_psu_hardreset_hook gbmc_reboot_hook hook_tail)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 0
  expect_streq "$(tr '\n' ' ' <"$trace")" "upgrade fail sync dhcp-status:POWERCYCLE:netboot powercycle (hook rc=9) "
}

testRebootCheckpointAloneExitsEarlyOnFailure() {
  reset_dhcp_lib
  local trace="$TEST_DIR/trace"
  : >"$trace"
  local rc=0
  (
    unset gbmc_reboot
    GBMC_BR_DHCP_HOOKS=()
    # shellcheck source=/dev/null
    source ./51-gbmc-reboot.sh
    update_netboot_status() { echo "status:$1:$3" >>"$trace"; }
    hook_fail() { echo "fail" >>"$trace"; return 19; }
    hook_tail() { echo "tail" >>"$trace"; }
    hooks=(hook_fail gbmc_reboot_hook hook_tail)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 19
  expect_streq "$(tr '\n' ' ' <"$trace")" "fail status:reboot_check:START status:reboot_check:FAIL "
}

testFailedRebootClosesStateAndExits() {
  reset_dhcp_lib
  local trace="$TEST_DIR/trace"
  : >"$trace"
  local rc=0
  (
    unset gbmc_reboot
    GBMC_BR_DHCP_HOOKS=()
    # shellcheck source=/dev/null
    source ./51-gbmc-reboot.sh
    update_netboot_status() { echo "status:$1:$3" >>"$trace"; }
    systemctl() { echo "systemctl-fail" >>"$trace"; return 25; }
    hook_set() { gbmc_reboot_needed=1; }
    hook_tail() { echo "tail" >>"$trace"; }
    hooks=(hook_set gbmc_reboot_hook hook_tail)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 25
  expect_streq "$(tr '\n' ' ' <"$trace")" \
    "status:reboot_check:START status:reboot_check:SUCCESS status:reboot:START status:reboot:SUCCESS systemctl-fail status:reboot:FAIL "
}

testNetbootExitClosesNetbootWithFirstFailure() {
  reset_dhcp_lib
  local log="$TEST_DIR/netboot_log"
  local status_file="$TEST_DIR/dhcp_status"
  local share="$TEST_DIR/share"
  rm -rf "$share"
  mkdir -p "$share/network" "$share/gbmc-br-lib" "$share/gbmc-br-dhcp"
  sed -e "s#/usr/share/#$share/#g" "$NET_LIB" >"$share/network/lib.sh" || exit
  sed -e "s#/usr/share/#$share/#g" "$GBMC_NET_LIB" >"$share/gbmc-net-lib.sh" || exit
  sed -e "s#/usr/share/#$share/#g" gbmc-br-lib.sh >"$share/gbmc-br-lib.sh" || exit
  cp "$TEST_DIR/gbmc-br-dhcp-lib.sh" "$share/gbmc-br-dhcp-lib.sh" || exit
  sed -e "s#/usr/share/#$share/#g" \
      -e "s#/run/#$TEST_DIR/run/#g" \
      -e "s#/var/google/#$TEST_DIR/var/#g" \
      gbmc-br-dhcp.sh >"$TEST_DIR/gbmc-br-dhcp.sh" || exit
  sed -e "s/@UPGRADE_REBOOT@/0/g" \
      -e "s/@COORDINATED_POWERCYCLE@/false/g" \
      50-gbmc-psu-hardreset.sh.in >"$share/gbmc-br-dhcp/50-gbmc-psu-hardreset.sh" || exit
  cp ./51-gbmc-reboot.sh "$share/gbmc-br-dhcp/51-gbmc-reboot.sh" || exit

  # 1. Early failing hook + checkpoint abort closes pwr_check and netboot,
  #    retaining the first failing hook message in /run/dhcp_status.
  cat >"$share/gbmc-br-dhcp/10-fail.sh" <<'EOF'
hook_early_fail() {
  update_netboot_status "upgrade" "Upgrade started" "START"
  update_netboot_status "upgrade" "Failed to fetch" "FAIL"
  return 17
}
GBMC_BR_DHCP_HOOKS+=(hook_early_fail)
EOF
  : >"$log"
  local rc=0
  (
    interface=l2br
    ipv4='' ipv6='' hostname='' fqdn='' bootfile_url='http://test'
    systemd-cat() { cat >>"$log"; }
    update-dhcp-status() { printf '%s:%s\n' "$1" "$2" >"$status_file"; }
    # shellcheck source=/dev/null
    source "$TEST_DIR/gbmc-br-dhcp.sh" bound
  ) || rc=$?
  expect_numeq "$rc" 17
  local last_status
  last_status="$(< "$status_file")"
  [[ "$last_status" == *'"State":"netboot","Code":"FAIL"'* ]] || fail
  [[ "$last_status" == *'DHCP failed with exit code 17 (upgrade: Failed to fetch)'* ]] || fail
  grep -q '"State":"pwr_check","Code":"START"' "$log" || fail
  grep -q '"State":"pwr_check","Code":"FAIL"' "$log" || fail
  expect_numeq "$(grep -c '"State":"netboot","Code":"FAIL"' "$log")" 1

  # 2. Late failing hook after checkpoints exits with its rc and closes netboot.
  rm -f "$share/gbmc-br-dhcp/10-fail.sh"
  cat >"$share/gbmc-br-dhcp/60-late-fail.sh" <<'EOF'
hook_late_fail() { return 29; }
GBMC_BR_DHCP_HOOKS+=(hook_late_fail)
EOF
  : >"$log"
  rc=0
  (
    interface=l2br
    ipv4='' ipv6='' hostname='' fqdn='' bootfile_url='http://test'
    systemd-cat() { cat >>"$log"; }
    update-dhcp-status() { printf '%s:%s\n' "$1" "$2" >"$status_file"; }
    # shellcheck source=/dev/null
    source "$TEST_DIR/gbmc-br-dhcp.sh" bound
  ) || rc=$?
  expect_numeq "$rc" 29
  last_status="$(< "$status_file")"
  [[ "$last_status" == *'"Message":"DHCP failed with exit code 29","State":"netboot","Code":"FAIL"'* ]] || fail
  expect_numeq "$(grep -c '"State":"netboot","Code":"FAIL"' "$log")" 1

  # 3. Outstanding hooks already emit netboot FAIL; exit trap must not duplicate it.
  rm -f "$share/gbmc-br-dhcp/60-late-fail.sh"
  cat >"$share/gbmc-br-dhcp/60-outstanding.sh" <<'EOF'
hook_outstanding() { GBMC_BR_DHCP_OUTSTANDING["pending"]=1; }
GBMC_BR_DHCP_HOOKS+=(hook_outstanding)
EOF
  : >"$log"
  rc=0
  (
    interface=l2br
    ipv4='' ipv6='' hostname='' fqdn='' bootfile_url='http://test'
    systemd-cat() { cat >>"$log"; }
    update-dhcp-status() { printf '%s:%s\n' "$1" "$2" >"$status_file"; }
    # shellcheck source=/dev/null
    source "$TEST_DIR/gbmc-br-dhcp.sh" bound
  ) || rc=$?
  expect_numeq "$rc" 1
  last_status="$(< "$status_file")"
  [[ "$last_status" == *'Outstanding DHCP hooks pending'* ]] || fail
  expect_numeq "$(grep -c '"State":"netboot","Code":"FAIL"' "$log")" 1

  # 4. Primary IP persistence failure prevents DONE completion.
  rm -f "$share/gbmc-br-dhcp/60-outstanding.sh"
  cat >"$share/gbmc-br-dhcp/10-stub-ip.sh" <<'EOF'
gbmc_br_set_ip() { return 0; }
gbmc_net_unmask_and_write() { return 1; }
EOF
  : >"$log"
  rc=0
  (
    interface=gbmcbr
    ipv4='' ipv6='fdb5:0481:10ce::1' hostname='' fqdn='' bootfile_url='http://test'
    systemd-cat() { cat >>"$log"; }
    update-dhcp-status() { printf '%s:%s\n' "$1" "$2" >"$status_file"; }
    # shellcheck source=/dev/null
    source "$TEST_DIR/gbmc-br-dhcp.sh" bound
  ) || rc=$?
  rm -f "$share/gbmc-br-dhcp/10-stub-ip.sh"
  expect_numeq "$rc" 1
  last_status="$(< "$status_file")"
  [[ "$last_status" == *'Failed to persist primary IP'* ]] || fail
  expect_numeq "$(grep -c '"State":"netboot","Code":"FAIL"' "$log")" 1

  # 5. Transient hostname succeeds before hooks, but persistent hostname write
  #    failure after hooks fails netboot instead of reporting DONE.
  cat >"$share/gbmc-br-dhcp/10-stub-ip.sh" <<'EOF'
gbmc_br_set_ip() { return 0; }
gbmc_net_unmask_and_write() { return 0; }
EOF
  : >"$log"
  rc=0
  (
    interface=gbmcbr
    ipv4='' ipv6='fdb5:0481:10ce::1' hostname='' fqdn='bmc.example.com' bootfile_url='http://test'
    hostnamectl() {
      if [[ "${1-}" == "--transient" ]]; then return 0; fi
      return 1
    }
    systemd-cat() { cat >>"$log"; }
    update-dhcp-status() { printf '%s:%s\n' "$1" "$2" >"$status_file"; }
    # shellcheck source=/dev/null
    source "$TEST_DIR/gbmc-br-dhcp.sh" bound
  ) || rc=$?
  expect_numeq "$rc" 1
  last_status="$(< "$status_file")"
  [[ "$last_status" == *'Failed to persist hostname bmc.example.com'* ]] || fail
  grep -q '"State":"dhcp_name","Code":"SUCCESS"' "$log" || fail
  expect_numeq "$(grep -c '"State":"netboot","Code":"FAIL"' "$log")" 1

  # 6. Transient hostname failure does not emit false dhcp_name SUCCESS.
  : >"$log"
  rc=0
  (
    interface=gbmcbr
    ipv4='' ipv6='fdb5:0481:10ce::1' hostname='' fqdn='bmc.example.com' bootfile_url='http://test'
    hostnamectl() { return 1; }
    hostname() { return 1; }
    systemd-cat() { cat >>"$log"; }
    update-dhcp-status() { printf '%s:%s\n' "$1" "$2" >"$status_file"; }
    # shellcheck source=/dev/null
    source "$TEST_DIR/gbmc-br-dhcp.sh" bound
  ) || rc=$?
  rm -f "$share/gbmc-br-dhcp/10-stub-ip.sh"
  expect_numeq "$rc" 1
  if grep -q '"State":"dhcp_name","Code":"SUCCESS"' "$log"; then fail; fi
  grep -q '"State":"dhcp_name","Code":"ONGOING"' "$log" || fail
}

testResetCheckpointsContinueWhenAllSucceed() {
  reset_dhcp_lib
  local trace="$TEST_DIR/trace"
  : >"$trace"
  local rc=0
  (
    source_reset_hooks 0 false
    update_netboot_status() { :; }
    hook_ok() { echo "ok" >>"$trace"; }
    hook_tail() { echo "tail" >>"$trace"; }
    hooks=(hook_ok gbmc_psu_hardreset_hook gbmc_reboot_hook hook_tail)
    gbmc_br_dhcp_run_hooks hooks
  ) || rc=$?
  expect_numeq "$rc" 0
  expect_streq "$(tr '\n' ' ' <"$trace")" "ok tail "
}

testDhcpRunHooksEmpty() {
  reset_dhcp_lib
  local hooks=()
  gbmc_br_dhcp_run_hooks hooks || fail
}

main
