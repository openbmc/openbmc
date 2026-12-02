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
else
  # shellcheck source=meta-google/recipes-google/test/test-sh/lib.sh
  source "$SYSROOT/usr/share/test/lib.sh"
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

testDhcpRunHooksStopsOnFailure() {
  reset_dhcp_lib
  local calls=()
  hook_first() { calls+=("first"); }
  hook_fail() { calls+=("fail"); return 42; }
  hook_after() { calls+=("after"); }
  local hooks=(hook_first hook_fail hook_after)
  expect_err 42 gbmc_br_dhcp_run_hooks hooks
  expect_streq "${calls[*]}" "first fail"
}

testDhcpRunHooksEmpty() {
  reset_dhcp_lib
  local hooks=()
  gbmc_br_dhcp_run_hooks hooks || fail
}

main
