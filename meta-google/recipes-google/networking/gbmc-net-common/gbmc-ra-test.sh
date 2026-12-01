#!/bin/bash
# shellcheck disable=SC2034
# shellcheck disable=SC2154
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
if [ -e ../gbmc-net-common.bb ]; then
  # shellcheck source=meta-google/recipes-google/test/test-sh/lib.sh
  source '../../test/test-sh/lib.sh'
  NET_SH_LIB="$(readlink -f ../network-sh/lib.sh)"
else
  # shellcheck source=meta-google/recipes-google/test/test-sh/lib.sh
  source "$SYSROOT/usr/share/test/lib.sh"
  NET_SH_LIB="$SYSROOT/usr/share/network/lib.sh"
fi

TEST_DIR="$(mktemp -d)"
trap 'rm -rf "$TEST_DIR"' EXIT
GBMC_NET_LIB="$(readlink -f gbmc-net-lib.sh)"

sed -e "s#/usr/share/network/lib.sh#$NET_SH_LIB#g" \
    -e "s#/usr/share/gbmc-net-lib.sh#$GBMC_NET_LIB#g" \
    -e "s#/run/last-ra/#$TEST_DIR/run/last-ra/#g" \
    -e "s#/var/google/last-ra/#$TEST_DIR/var/last-ra/#g" \
    gbmc-ra.sh >"$TEST_DIR/gbmc-ra.sh"

emit_ra() {
  local rtr="$1" mac="$2" pfx="$3" domain="$4"
  printf '\r\n'
  printf 'Router lifetime          :     1800 seconds\r\n'
  [[ -z $pfx ]] || printf ' Prefix                   : %s\r\n' "$pfx"
  printf ' Source link-layer address: %s\r\n' "$mac"
  [[ -z $domain ]] || printf ' DNS search list          : %s \r\n' "$domain"
  printf ' from %s\r\n' "$rtr"
}

reload_ra_sh() {
  rm -rf "${TEST_DIR:?}/run" "${TEST_DIR:?}/var"
  mkdir -p "$TEST_DIR/run" "$TEST_DIR/var"
  RA_IF=eth0
  IP_OFFSET=1
  ROUTE_METRIC=700
  GBMC_RA_NO_LOOP=1
  mock_now=0
  sleep() { :; }
  ip() { :; }
  gbmc_net_route_table_for_intf() { echo 1005; }
  # shellcheck source=/dev/null
  source "$TEST_DIR/gbmc-ra.sh"
  gbmc_ra_now() { local -n _mock_now_out="$1"; _mock_now_out=$mock_now; }
}

testRaRetriesFailedCallbacks() {
  reload_ra_sh

  local rtr_rc=1 pfx_rc=1 fqdn_rc=1
  local rtr_calls=0 pfx_calls=0 fqdn_calls=0
  local call_order=()
  update_rtr() { (( ++rtr_calls )); call_order+=(rtr); return "$rtr_rc"; }
  update_pfx() { (( ++pfx_calls )); call_order+=(pfx); return "$pfx_rc"; }
  update_fqdn() { (( ++fqdn_calls )); call_order+=(fqdn); return "$fqdn_rc"; }
  gbmc_ra_rdisc6() {
    emit_ra fe80::1 aa:bb:cc:dd:ee:01 fd01:2:3:4:fd00::/76 bmc-nfd00.prod.google.com
  }

  # 1. update_pfx runs before update_rtr; when update_rtr fails, old_rtr stays
  #    invalid and fqdn is skipped
  gbmc_ra_step
  expect_numeq "$pfx_calls" 1
  expect_numeq "$rtr_calls" 1
  expect_numeq "$fqdn_calls" 0
  expect_streq "${call_order[*]}" "pfx rtr"
  expect_streq "$old_rtr" "invalid"
  expect_streq "$old_pfx" ""

  # 2. update_rtr succeeds, update_pfx and update_fqdn fail: old_rtr advances,
  #    old_pfx and old_fqdn remain empty so next RA retries them
  rtr_rc=0
  gbmc_ra_step
  expect_numeq "$rtr_calls" 2
  expect_numeq "$pfx_calls" 2
  expect_numeq "$fqdn_calls" 1
  expect_streq "$old_rtr" "fe80::1"
  expect_streq "$old_pfx" ""
  expect_streq "$old_fqdn" ""

  # 3. update_pfx succeeds, update_fqdn still fails: update_rtr is not re-run,
  #    old_pfx advances, old_fqdn still retries next step
  pfx_rc=0
  gbmc_ra_step
  expect_numeq "$rtr_calls" 2
  expect_numeq "$pfx_calls" 3
  expect_numeq "$fqdn_calls" 2
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  expect_streq "$old_fqdn" ""

  # 4. update_fqdn succeeds: only update_fqdn runs, then steady-state is quiet
  fqdn_rc=0
  gbmc_ra_step
  expect_numeq "$rtr_calls" 2
  expect_numeq "$pfx_calls" 3
  expect_numeq "$fqdn_calls" 3
  expect_streq "$old_fqdn" "bmc-nfd01.prod.google.com"

  gbmc_ra_step
  expect_numeq "$rtr_calls" 2
  expect_numeq "$pfx_calls" 3
  expect_numeq "$fqdn_calls" 3

  unset -f update_rtr update_pfx update_fqdn gbmc_ra_rdisc6 gbmc_ra_now sleep ip gbmc_net_route_table_for_intf
}

testDefaultUpdateFqdnPropagatesFailure() {
  reload_ra_sh

  local hostnamectl_rc=1
  local set_calls=0
  hostnamectl() { (( ++set_calls )); return "$hostnamectl_rc"; }

  expect_err 0 default_update_fqdn ""
  expect_numeq "$set_calls" 0

  expect_err 1 default_update_fqdn "bmc-nfd01.prod.google.com"
  expect_numeq "$set_calls" 1

  hostnamectl_rc=0
  expect_err 0 default_update_fqdn "bmc-nfd01.prod.google.com"
  expect_numeq "$set_calls" 2

  unset -f hostnamectl gbmc_ra_now sleep ip gbmc_net_route_table_for_intf
}

testEmptyPioAndWithdrawal() {
  reload_ra_sh

  local rtr_calls=0 pfx_calls=0 fqdn_calls=0 last_pfx=unset
  update_rtr() { (( ++rtr_calls )); return 0; }
  update_pfx() { (( ++pfx_calls )); last_pfx="$1"; return 0; }
  update_fqdn() { (( ++fqdn_calls )); return 0; }

  # 1. ToR RA without a :fdxx: PIO or DNSSL never invokes update_pfx/update_fqdn
  gbmc_ra_rdisc6() { emit_ra fe80::1 aa:bb:cc:dd:ee:01 '' ''; }
  gbmc_ra_step
  expect_numeq "$rtr_calls" 1
  expect_numeq "$pfx_calls" 0
  expect_numeq "$fqdn_calls" 0
  expect_streq "$old_pfx" ""

  # 2. RA with a valid PIO configures the prefix
  gbmc_ra_rdisc6() {
    emit_ra fe80::1 aa:bb:cc:dd:ee:01 fd01:2:3:4:fd00::/80 bmc-nfd00.prod.google.com
  }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 1
  expect_streq "$last_pfx" "fd01:2:3:4:fd01::"
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"

  # 3. Interim RA omitting PIO preserves old_pfx without wiping it
  gbmc_ra_rdisc6() { emit_ra fe80::1 aa:bb:cc:dd:ee:01 '' ''; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 1
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"

  # 4. RA carrying both a new active PIO and a trailing 0-lifetime withdrawn PIO
  #    selects the active PIO rather than the withdrawn one
  gbmc_ra_rdisc6() {
    printf '\r\n'
    printf 'Router lifetime          :     1800 seconds\r\n'
    printf ' Prefix                   : fd01:2:3:5:fd00::/80\r\n'
    printf '  Valid time              :      120 (0x00000078) seconds\r\n'
    printf ' Prefix                   : fd01:2:3:4:fd00::/80\r\n'
    printf '  Valid time              :        0 (0x00000000) seconds\r\n'
    printf ' Source link-layer address: aa:bb:cc:dd:ee:01\r\n'
    printf ' from fe80::1\r\n'
  }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 2
  expect_streq "$last_pfx" "fd01:2:3:5:fd01::"
  expect_streq "$old_pfx" "fd01:2:3:5:fd01::"

  # 5. Explicit 0-lifetime PIO withdrawal with no replacement clears old_pfx
  gbmc_ra_rdisc6() {
    printf '\r\n'
    printf 'Router lifetime          :     1800 seconds\r\n'
    printf ' Prefix                   : fd01:2:3:5:fd00::/80\r\n'
    printf '  Valid time              :        0 (0x00000000) seconds\r\n'
    printf ' Source link-layer address: aa:bb:cc:dd:ee:01\r\n'
    printf ' from fe80::1\r\n'
  }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 3
  expect_streq "$last_pfx" ""
  expect_streq "$old_pfx" ""

  unset -f update_rtr update_pfx update_fqdn gbmc_ra_rdisc6 gbmc_ra_now sleep ip gbmc_net_route_table_for_intf
}

testPfxExpire() {
  local rtr_calls=0 pfx_calls=0 last_pfx=unset pfx_rc=0
  local ra_pfx=fd01:2:3:4:fd00::/80
  ra_with_pfx() { emit_ra fe80::a aa:bb:cc:dd:ee:01 "$ra_pfx" ''; }
  ra_without_pfx() { emit_ra fe80::a aa:bb:cc:dd:ee:01 '' ''; }
  ra_none() { :; }
  mock_callbacks() {
    update_rtr() { (( ++rtr_calls )); return 0; }
    update_pfx() { (( ++pfx_calls )); last_pfx="$1"; return "$pfx_rc"; }
    update_fqdn() { return 0; }
  }

  # 1. Primary BMC advertisement coming and going resets the GBMC_RA_EXPIRE
  #    deadline without churning the address, and expires it together with the
  #    router once gone for GBMC_RA_EXPIRE (180s)
  reload_ra_sh
  mock_now=0
  mock_callbacks
  gbmc_ra_rdisc6() { ra_with_pfx; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 1
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  expect_streq "$old_rtr" "fe80::a"
  # Gone briefly (< 180s), then comes back: stays up without calling update_pfx
  mock_now=90
  gbmc_ra_rdisc6() { ra_none; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 1
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  expect_streq "$old_rtr" "fe80::a"
  mock_now=120
  gbmc_ra_rdisc6() { ra_with_pfx; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 1
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  # Gone again: survives past original 180s until 120 + 180 = 300s, then drops
  mock_now=200
  gbmc_ra_rdisc6() { ra_none; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 1
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  mock_now=295
  gbmc_ra_step
  expect_numeq "$pfx_calls" 1
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  mock_now=305
  gbmc_ra_step
  expect_numeq "$pfx_calls" 2
  expect_streq "$last_pfx" ""
  expect_streq "$old_pfx" ""
  expect_streq "$old_rtr" "invalid"
  # Primary BMC coming back after expiry configures the address again
  mock_now=320
  gbmc_ra_rdisc6() { ra_with_pfx; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 3
  expect_streq "$last_pfx" "fd01:2:3:4:fd01::"
  expect_streq "$old_rtr" "fe80::a"

  # 2. Router still sending RAs but omitting the PIO keeps the prefix until
  #    GBMC_RA_EXPIRE, then expires it while keeping the router
  mock_now=410
  gbmc_ra_rdisc6() { ra_without_pfx; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 3
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  mock_now=495
  gbmc_ra_step
  expect_numeq "$pfx_calls" 3
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  mock_now=505
  gbmc_ra_step
  expect_numeq "$pfx_calls" 4
  expect_streq "$last_pfx" ""
  expect_streq "$old_pfx" ""
  expect_streq "$old_rtr" "fe80::a"
  # Advertising the PIO again configures it back
  mock_now=520
  gbmc_ra_rdisc6() { ra_with_pfx; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 5
  expect_streq "$last_pfx" "fd01:2:3:4:fd01::"

  # 3. Failing over to a secondary router without a prefix drops old_pfx, and
  #    the primary returning with a prefix takes over and restores it
  mock_now=600
  gbmc_ra_rdisc6() { emit_ra fe80::b aa:bb:cc:dd:ee:02 '' ''; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 5
  expect_streq "$old_rtr" "fe80::a"
  mock_now=705
  gbmc_ra_step
  expect_numeq "$pfx_calls" 6
  expect_streq "$last_pfx" ""
  expect_streq "$old_pfx" ""
  expect_streq "$old_rtr" "fe80::b"
  mock_now=710
  gbmc_ra_rdisc6() { ra_with_pfx; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 7
  expect_streq "$last_pfx" "fd01:2:3:4:fd01::"
  expect_streq "$old_rtr" "fe80::a"

  # 4. Transient update_pfx "" failure on router expiry retries cleanly
  mock_now=895
  pfx_rc=1
  gbmc_ra_rdisc6() { ra_none; }
  gbmc_ra_step
  expect_numeq "$pfx_calls" 8
  expect_streq "$old_pfx" "fd01:2:3:4:fd01::"
  expect_streq "$old_rtr" "fe80::a"
  pfx_rc=0
  gbmc_ra_step
  expect_numeq "$pfx_calls" 9
  expect_streq "$last_pfx" ""
  expect_streq "$old_pfx" ""
  expect_streq "$old_rtr" "invalid"

  unset -f update_rtr update_pfx update_fqdn gbmc_ra_rdisc6 gbmc_ra_now sleep ip gbmc_net_route_table_for_intf
  unset -f ra_with_pfx ra_without_pfx ra_none mock_callbacks
}

main
