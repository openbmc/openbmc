#!/bin/bash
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

# Run the scripts against a scratch root instead of /run, /var and /usr/share
TEST_DIR="$(mktemp -d)"
trap 'rm -rf "$TEST_DIR"' EXIT
RUN="$TEST_DIR/run"
NETD="$RUN/systemd/network"
mkdir -p "$TEST_DIR/share/network" "$TEST_DIR/share/gbmc-br-lib" || exit
sed_for_test() {
  sed -e 's,@NCSI_IF@,,g' \
    -e "s#/usr/share/#$TEST_DIR/share/#g" \
    -e "s#/run/#$RUN/#g" \
    -e "s#/sys/#$TEST_DIR/sys/#g" \
    -e "s#/var/google/#$TEST_DIR/var/#g" \
    -e "s#/etc/#$TEST_DIR/etc/#g" \
    "$1" >"$2"
}
sed_for_test "$NET_LIB" "$TEST_DIR/share/network/lib.sh" || exit
sed_for_test "$GBMC_NET_LIB" "$TEST_DIR/share/gbmc-net-lib.sh" || exit
sed_for_test gbmc-br-lib.sh "$TEST_DIR/share/gbmc-br-lib.sh" || exit
sed_for_test gbmc-br-from-ra.sh "$TEST_DIR/gbmc-br-from-ra.sh" || exit
sed_for_test gbmc-br-gw-src.sh.in "$TEST_DIR/gbmc-br-gw-src.sh" || exit

# Normally provided by gbmc-ip-monitor
MOCK_NOW=100
# shellcheck disable=SC2034  # nameref
gbmc_ip_monitor_uptime() {
  local -n mock_uptime_out="$1"
  mock_uptime_out="$MOCK_NOW"
}
declare -A mock_timers=()
gbmc_ip_monitor_timer() {
  mock_timers["$1"]="$2"
}
mock_defers=0
gbmc_ip_monitor_defer() {
  (( ++mock_defers ))
}
declare -A mock_idle=()
gbmc_ip_monitor_idle() {
  mock_idle["$1"]="$2"
}
gbmc_ip_monitor_timer_cancel() {
  unset 'mock_timers[$1]' 'mock_idle[$1]'
}
gbmc_ip_monitor_grace_start() {
  local -n _grace_start_map="$1"
  [[ -z ${_grace_start_map["$2"]-} ]] || return 0
  _grace_start_map["$2"]=$(( MOCK_NOW + $3 ))
  gbmc_ip_monitor_timer "$4" "$3"
}
gbmc_ip_monitor_grace_clear() {
  local -n _grace_clear_map="$1"
  unset '_grace_clear_map[$2]'
}
gbmc_ip_monitor_grace_expire() {
  local -n _grace_expire_map="$1"
  local timer="$2" cb="$3" next='' key
  for key in "${!_grace_expire_map[@]}"; do
    local deadline="${_grace_expire_map["$key"]}"
    if (( deadline <= MOCK_NOW )); then
      unset '_grace_expire_map[$key]'
      "$cb" "$key" || true
    elif [[ -z $next ]] || (( deadline < next )); then
      next=$deadline
    fi
  done
  if [[ -n $next ]]; then
    gbmc_ip_monitor_timer "$timer" $(( next - MOCK_NOW ))
  else
    gbmc_ip_monitor_timer_cancel "$timer"
  fi
}
systemctl() { :; }

# shellcheck source=meta-google/recipes-google/networking/gbmc-bridge/gbmc-br-from-ra.sh
source "$TEST_DIR/gbmc-br-from-ra.sh" || exit
# shellcheck source=meta-google/recipes-google/networking/gbmc-bridge/gbmc-br-gw-src.sh.in
source "$TEST_DIR/gbmc-br-gw-src.sh" || exit

mock_reloads=0
gbmc_net_networkd_reload() {
  rm -f "$GBMC_NET_RELOAD_DIR/networkd/dirty"
  (( ++mock_reloads ))
}
gbmc_net_nftables_reload() { :; }

# The ip(8) mock: route lookups and default routes come from the variables
# below, everything else is recorded in ip_calls
declare -A mock_route_get=()
mock_defaults=()
ip_calls=()
ip() {
  if [[ $* == '-6 route get 2000:: from '* ]]; then
    echo "$6" >>"$TEST_DIR/route_gets"
    [[ -n ${mock_route_get["$6"]-} ]] || return 2
    echo "${mock_route_get["$6"]}"
  elif [[ $* == '-6 route show default' ]]; then
    printf '%s\n' "${mock_defaults[@]}"
  elif [[ $* == '-6 rule del '* ]]; then
    ip_calls+=("$*")
    return 1
  else
    ip_calls+=("$*")
  fi
}

orig_funcs="$(declare -f)"
reset_state() {
  eval "$orig_funcs"
  rm -rf "${RUN:?}" "${TEST_DIR:?}/sys" "${TEST_DIR:?}/var" "${TEST_DIR:?}/etc"
  mkdir -p "$NETD"
  mock_reloads=0
  mock_defers=0
  gbmc_br_gw_src_ips=()
  gbmc_br_gw_src_routes=()
  gbmc_br_gw_src_disabled=()
  gbmc_br_gw_src_conf=()
  gbmc_br_gw_src_adv_cur=()
  gbmc_br_gw_src_adv_gone=()
  gbmc_br_gw_src_br_routes=()
  # shellcheck disable=SC2034  # grace map, used by name
  gbmc_br_gw_src_br_gone=()
  gbmc_br_gw_src_br_installed=()
  gbmc_br_gw_src_br_rts=()
  gbmc_br_gw_src_br_slaac_cur=()
  gbmc_br_from_ra_init=
  gbmc_br_from_ra_mac=
  gbmc_br_from_ra_pfxs=()
  gbmc_br_from_ra_self_ips=()
  gbmc_br_from_ra_del_addrs=()
  # shellcheck disable=SC2034  # grace maps, used by name
  gbmc_br_from_ra_gone=()
  gbmc_br_from_ra_prev_addrs=()
  gbmc_br_from_ra_routes=()
  # shellcheck disable=SC2034  # grace maps, used by name
  gbmc_br_from_ra_routes_gone=()
  gbmc_br_from_ra_prev_routes=()
  gbmc_br_from_ra_port_carrier=()
  gbmc_br_gw_tables=()
  gbmc_br_table_gws=()
  gbmc_br_from_rule_owners=()
  gbmc_br_from_rules=()
  primary_ip_from_br=
  mock_route_get=()
  mock_defaults=()
  mock_timers=()
  mock_idle=()
  gbmc_br_gw_src_rt_cache=()
  gbmc_br_gw_src_rt_gen=0
  : >"$TEST_DIR/route_gets"
  ip_calls=()
  MOCK_NOW=100
}

# Writes a gateway drop-in to both networkd directories
# Arguments:
#   $1: Interface
#   $2: Drop-in file name
#   $3: Contents
write_gw_conf() {
  local dir
  for dir in "$NETD"/{00,}-bmc-"$1".network.d; do
    mkdir -p "$dir"
    printf '%s' "$3" >"$dir/$2"
  done
}

expect_keys() {
  local -n expect_keys_arr="$1"
  shift
  local got want
  got="$(printf '%s\n' "${!expect_keys_arr[@]}" | sort)"
  want="$(printf '%s\n' "$@" | sort)"
  [[ $got == "$want" ]] && return
  echo "  Line ${BASH_LINENO[0]} keys '$got' != '$want'" >&2
  test_err=1
}

test_tray_metric() {
  reset_state
  local metric out
  for metric in 700:1070 800:1080 900:1090 1800:2080 1900:2090; do
    gbmc_br_tray_metric out "${metric%:*}" || fail
    expect_numeq "$out" "${metric#*:}"
  done
  for metric in 0 "$GBMC_BR_ADV_LEGACY_MARK" 70 705 1000 1050 2000 2080 abc ''; do
    expect_err 1 gbmc_br_tray_metric out "$metric"
  done
}

test_adv_pfx_metric() {
  reset_state
  local pair want hex pfx metric
  for pair in "$GBMC_BR_ADV_LEGACY_MARK:10" 700:2bc0 800:3200 900:3840 1800:7080 1900:76c0; do
    want="${pair%:*}"
    hex="${pair#*:}"
    gbmc_br_adv_pfx pfx 2002:a05:66d0:476a:fd01::1 "$want" || fail
    expect_streq "$pfx" "2002:a05:66d0:476a::$hex"
    gbmc_br_adv_metric metric "$pfx" || fail
    expect_numeq "$metric" "$want"
  done
  # Full 12-bit range (0..4095) in the upper 12 bits of the last hextet
  gbmc_br_adv_pfx pfx 2002:a05:66d0:476a:fd01::1 0 || fail
  expect_streq "$pfx" '2002:a05:66d0:476a::'
  gbmc_br_adv_metric metric "$pfx" || fail
  expect_numeq "$metric" 0
  gbmc_br_adv_pfx pfx 2002:a05:66d0:476a:fd01::1 4095 || fail
  expect_streq "$pfx" '2002:a05:66d0:476a::fff0'
  gbmc_br_adv_metric metric "$pfx" || fail
  expect_numeq "$metric" 4095
  for metric in -1 4096 10000 abc ''; do
    expect_err 1 gbmc_br_adv_pfx pfx 2002:a05:66d0:476a:fd01::1 "$metric"
  done
  # Non-zero bits outside the /64 and upper 12 bits of the last hextet fail
  for pfx in 2002:a05:66d0:476a::1 2002:a05:66d0:476a:fd01::3200 \
      2002:a05:66d0:476a::3201 z::; do
    expect_err 1 gbmc_br_adv_metric metric "$pfx"
  done
}

test_stale_key_replace() {
  reset_state
  local update_calls=0
  gbmc_br_gw_src_update() { (( ++update_calls )); }
  gbmc_br_set_router() { :; }
  local primary_calls=()
  gbmc_br_config_primary_ip() { primary_calls+=("$2 $1"); }
  local old='default via fe80::1 dev front0 src 2001:db8::1 metric 800 pref medium'
  local fallback='default via fe80::1 dev front0 src 2001:db8::1 metric 1800 pref medium'
  local disabled='default via fe80::3 dev front0 metric 800 onlink pref medium'
  local other='default via fe80::4 dev front1 src 2001:db8::1 metric 800 pref medium'
  gbmc_br_gw_src_routes=(["$old"]=1 ["$fallback"]=1 ["$disabled"]=1 ["$other"]=1)
  gbmc_br_gw_src_disabled=(["$disabled"]=1)

  # gbmc-ra replaced the router at the same metric, without a delete event
  change=route action=add
  route='default via fe80::2 dev front0 proto static metric 800 pref medium'
  gbmc_br_gw_src_hook
  local new='default via fe80::2 dev front0 metric 800 pref medium'
  expect_keys gbmc_br_gw_src_routes "$new" "$fallback" "$other"
  expect_keys gbmc_br_gw_src_disabled
  expect_numeq "${#primary_calls[@]}" 1
  expect_streq "${primary_calls[0]-}" "del $old"
  # Recomputed once the pending events are processed
  expect_numeq "$update_calls" 0
  expect_streq "${mock_idle[gbmc-br-gw-src-update]-}" 1

  # Our own source change of it only replaces its key
  route='default via fe80::2 dev front0 proto static src 2001:db8::1 metric 800 pref medium'
  gbmc_br_gw_src_hook
  expect_keys gbmc_br_gw_src_routes \
    'default via fe80::2 dev front0 src 2001:db8::1 metric 800 pref medium' \
    "$fallback" "$other"

  # Only a different router takes the primary route with it, not a source
  # change through the same one
  route='default via fe80::2 dev front0 proto static src 2001:db8::9 metric 800 pref medium'
  gbmc_br_gw_src_hook
  expect_keys gbmc_br_gw_src_routes \
    'default via fe80::2 dev front0 src 2001:db8::9 metric 800 pref medium' \
    "$fallback" "$other"
  expect_numeq "${#primary_calls[@]}" 1
}

test_disabled_gate() {
  local route='default via fe80::1 dev front0 metric 800 onlink pref medium'
  local dyn=$'[Route]\nGateway=fe80::1\nGatewayOnLink=true\nMetric=800\n'

  # gbmc-ra dropped the router, it must not come back with a source
  reset_state
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_disabled=(["$route"]=1)
  gbmc_br_gw_src_ips=([2001:db8::1]=15)
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_routes
  expect_keys gbmc_br_gw_src_disabled
  [[ ${ip_calls[*]} != *'route replace'* ]] || fail
  [ ! -e "$RUN/gbmc-net-route-src/front0/800" ] || fail

  # Still configured: it comes back with the address that has no route out
  # of anything else, as it would route out of it
  reset_state
  write_gw_conf front0 10-gateway-dyn.conf "$dyn"
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_disabled=(["$route"]=1)
  gbmc_br_gw_src_ips=([2001:db8::1]=15)
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled
  expect_streq "${ip_calls[*]}" \
    "route replace $route src 2001:db8::1 proto static"
  local cur
  read -r cur <"$RUN/gbmc-net-route-src/front0/800" || fail
  expect_streq "$cur" 'fe80::1 2001:db8::1'
  IFS= read -r -d '' cur <"$NETD/-bmc-front0.network.d/10-gateway-dyn.conf"
  expect_streq "$cur" "${dyn}PreferredSource=2001:db8::1"$'\n'

  # Not for an address routing out of a more preferred uplink
  reset_state
  write_gw_conf front0 10-gateway-dyn.conf "$dyn"
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_disabled=(["$route"]=1)
  gbmc_br_gw_src_ips=([2001:db8::1]=15)
  mock_route_get=([2001:db8::1]='2000:: from 2001:db8::1 via fe80::5 dev eth9 proto static metric 512 pref medium')
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled "$route"
  expect_streq "${ip_calls[*]}" ''

  # Nor for an address in the gbmcbr prefix of another BMC, even while its
  # policy rule is missing and it routes out of a less preferred uplink
  reset_state
  write_gw_conf front0 10-gateway-dyn.conf "$dyn"
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_disabled=(["$route"]=1)
  local peer=2001:db8:0:2:fd00:aaaa:bbbb:cccc
  gbmc_br_gw_src_ips=(["$peer"]=15)
  declare -gA gbmc_br_from_ra_pfxs=([2001:db8:0:2:fd00::/80]=1)
  mock_route_get=(["$peer"]="2000:: from $peer via fe80::6 dev ncsi0 proto static metric 900 pref medium")
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled "$route"
  expect_streq "${ip_calls[*]}" ''
  gbmc_br_from_ra_pfxs=()
}

# Counts the route lookups since the last reset_state
# shellcheck disable=SC2034  # nameref
route_gets() {
  local -n route_gets_out="$1"
  local -a lines=()
  mapfile -t lines <"$TEST_DIR/route_gets"
  route_gets_out=${#lines[@]}
}

test_rt_cache() {
  reset_state
  local ip=2001:db8::1
  local eth9="2000:: from $ip via fe80::5 dev eth9 proto static metric 512 pref medium"
  local eth8="2000:: from $ip via fe80::6 dev eth8 proto static metric 600 pref medium"
  mock_route_get=(["$ip"]="$eth9")
  local rt n
  gbmc_br_gw_src_rt_get rt "$ip"
  expect_streq "$rt" "$eth9"
  gbmc_br_gw_src_rt_get rt "$ip"
  expect_streq "$rt" "$eth9"
  route_gets n
  expect_numeq "$n" 1

  # Events that can't change it keep it
  mock_route_get=(["$ip"]="$eth8")
  local ev
  for ev in 'addr' \
      'route 2001:db8::/64 dev gbmcbr proto kernel metric 256 pref medium' \
      'route 2001:db8::3200/125 via fe80::9 dev gbmcbr proto ra metric 1024' \
      'route local 2001:db8::1 dev gbmcbr table local proto kernel metric 0'; do
    change="${ev%% *}"
    route="${ev#* }"
    expect_err 1 gbmc_br_gw_src_rt_invalidate
  done
  gbmc_br_gw_src_rt_get rt "$ip"
  expect_streq "$rt" "$eth9"

  # Default routes in any table, covering routes, rules and links drop it
  for ev in 'route default via fe80::6 dev eth8 proto static metric 600' \
      'route default via fe80::7 dev gbmcbr table 3001 proto static' \
      'route unreachable default dev lo table 1003 metric 1024' \
      'route 2000::/3 via fe80::6 dev eth8' \
      'rule x' 'link x'; do
    change="${ev%% *}"
    route="${ev#* }"
    gbmc_br_gw_src_rt_invalidate || fail
    gbmc_br_gw_src_rt_get rt "$ip"
    expect_streq "$rt" "$eth8"
    gbmc_br_gw_src_rt_cache=(["$ip"]="$gbmc_br_gw_src_rt_gen $eth9")
  done
}

test_update_batched() {
  reset_state
  gbmc_br_gw_src_ips=([2001:db8::1]=15)
  mock_route_get=(
    [2001:db8::1]='2000:: from 2001:db8::1 via fe80::1 dev front0 metric 800'
    [2001:db8::2]='2000:: from 2001:db8::2 via fe80::2 dev front1 metric 801')
  # A burst of route and address events only requests a recompute
  change=route action=add
  route='default via fe80::1 dev front0 proto ra metric 800 expires 1799sec pref medium'
  gbmc_br_gw_src_hook
  route='default via fe80::2 dev front1 proto ra metric 801 expires 1799sec pref medium'
  gbmc_br_gw_src_hook
  change=addr action=add intf=gbmcbr scope=global fam=inet6 flags='' ip=2001:db8::2
  gbmc_br_gw_src_hook
  expect_streq "${ip_calls[*]}" ''
  local n
  route_gets n
  expect_numeq "$n" 0
  expect_streq "${mock_idle[gbmc-br-gw-src-update]-}" 1
  expect_streq "${mock_idle[gbmc-br-gw-src-br-update]-}" 1
  # Which runs once, for everything
  change=timer timer=gbmc-br-gw-src-update
  gbmc_br_gw_src_hook
  route_gets n
  expect_numeq "$n" 2
  local -a changes=()
  local call
  for call in "${ip_calls[@]}"; do
    [[ $call == 'route change '* ]] && changes+=("$call")
  done
  expect_numeq "${#changes[@]}" 2
  # Lookups are reused until something changes the routes
  gbmc_br_gw_src_hook
  route_gets n
  expect_numeq "$n" 2
}

test_nic_dev() {
  reset_state
  local saved_if="$gbmc_br_gw_src_ncsi_if"
  gbmc_br_gw_src_ncsi_if=ncsi0
  local nic

  # Without any recorded NIC prefix, NIC addresses go to the NCSI interface
  nic=
  gbmc_br_gw_src_nic_dev nic 2001:db8:0:1:fd01::1 || fail
  expect_streq "$nic" ncsi0
  expect_err 1 gbmc_br_gw_src_nic_dev nic 2001:db8:0:1::1

  # The /76 recorded for a NIC interface
  mkdir -p "$RUN/ncsi-ips"
  echo 2001:db8:0:1:fd01:: >"$RUN/ncsi-ips/eth1"
  nic=
  gbmc_br_gw_src_nic_dev nic 2001:db8:0:1:fd0f::5 || fail
  expect_streq "$nic" eth1
  expect_err 1 gbmc_br_gw_src_nic_dev nic 2001:db8:0:1:fd11::5
  expect_err 1 gbmc_br_gw_src_nic_dev nic 2001:db8:0:3:fd01::1

  gbmc_br_gw_src_ncsi_if="$saved_if"
}

test_disabled_load() {
  reset_state
  write_gw_conf front0 10-gateway.conf $'[Neighbor]\nMACAddress=00:11:22:33:44:55\nAddress=fe80::1\n[Route]\nGateway=fe80::1\nGatewayOnLink=true\nMetric=512\nTable=1002\n[Route]\nGateway=fe80::1\nGatewayOnLink=true\nMetric=1800\n'
  write_gw_conf front0 10-gateway-dyn.conf $'[Route]\nGateway=fe80::1\nGatewayOnLink=true\nMetric=800\n'
  write_gw_conf gbmcbr 10-gateway-dyn.conf $'[Route]\nGateway=fe80::7\nGatewayOnLink=true\nMetric=1000\n'
  mock_defaults=('default via fe80::1 dev front0 proto static metric 1800 pref medium')
  gbmc_br_gw_src_disabled_load
  local route='default via fe80::1 dev front0 metric 800 onlink pref medium'
  expect_keys gbmc_br_gw_src_disabled "$route"
  expect_keys gbmc_br_gw_src_routes "$route"
}

test_adv_withdraw() {
  reset_state
  local conf="$NETD/00-bmc-gbmcbr.network.d/70-ip-hybrid-route.conf"
  local wd125="$NETD/00-bmc-gbmcbr.network.d/45-withdrawn-IPv6RoutePrefix-2001:db8:1:2::3200_125.conf"
  local wd124="$NETD/00-bmc-gbmcbr.network.d/45-withdrawn-IPv6RoutePrefix-2001:db8:1:2::10_124.conf"
  local adv=$'[IPv6RoutePrefix]\nRoute=2001:db8:1:2::10/124\nLifetimeSec=120\n'
  adv+=$'[IPv6RoutePrefix]\nRoute=2001:db8:1:2::3200/125\nLifetimeSec=120\n'
  local up='default via fe80::1 dev front0 proto static src 2001:db8:1:2::1 metric 800 pref medium'
  gbmc_br_gw_src_ips=([2001:db8:1:2::1]=15)
  mock_defaults=("$up" 'default via fe80::9 dev gbmcbr proto static src 2001:db8:1:2::1 metric 1080 pref medium')
  gbmc_br_gw_src_adv_update
  local cur=
  IFS= read -r -d '' cur <"$conf"
  expect_streq "$cur" "$adv"
  expect_keys gbmc_br_gw_src_adv_cur 2001:db8:1:2::3200/125 2001:db8:1:2::10/124

  # A linkdown route is withdrawn right away along with its marked /124
  mock_defaults=("${up/ pref medium/ linkdown pref medium}")
  gbmc_br_gw_src_adv_update
  [ ! -e "$conf" ] || fail
  [ -e "$wd125" ] || fail
  [ -e "$wd124" ] || fail
  expect_keys gbmc_br_gw_src_adv_cur

  # And advertised again once it is back
  mock_defaults=("$up")
  gbmc_br_gw_src_adv_update
  [ ! -e "$wd125" ] || fail
  [ ! -e "$wd124" ] || fail
  [ -e "$conf" ] || fail

  # A route that goes missing is kept for the grace period along with its /124
  mock_defaults=()
  gbmc_br_gw_src_adv_update
  [ -e "$conf" ] || fail
  [ ! -e "$wd125" ] || fail
  [ ! -e "$wd124" ] || fail
  expect_numeq "${mock_timers[gbmc-br-gw-src-adv]-}" "$GBMC_BR_RA_GRACE"
  MOCK_NOW=$(( MOCK_NOW + GBMC_BR_RA_GRACE ))
  gbmc_br_gw_src_adv_update
  [ ! -e "$conf" ] || fail
  [ -e "$wd125" ] || fail
  [ -e "$wd124" ] || fail

  # A restart picks up what the previous instance advertised (both /125 and /124)
  gbmc_br_gw_src_adv_cur=()
  write_gw_conf gbmcbr 70-ip-hybrid-route.conf "$adv"
  gbmc_br_gw_src_adv_load
  expect_keys gbmc_br_gw_src_adv_cur 2001:db8:1:2::3200/125 2001:db8:1:2::10/124
}

test_br_update() {
  reset_state
  gbmc_br_gw_src_ips=(
    [2001:db8:1:2:fd02::]=10
    [2001:db8:1:3:fd02::]=10)
  gbmc_br_gw_src_br_routes=(
    [2001:db8:1:2::2bc0/125]=fe80::1
    [2001:db8:1:2::3200/125]=fe80::1
    [2001:db8:1:3::3840/125]=fe80::1
    [2001:db8:1:2::7080/125]=fe80::1
    [2001:db8:1:3::76c0/125]=fe80::1
    [2001:db8:1:2::1/124]=fe80::2)
  gbmc_br_gw_src_br_update
  expect_keys gbmc_br_gw_src_br_installed 1070 1080 1090 1101 2080 2090
  expect_streq "${gbmc_br_gw_src_br_installed[1070]}" 'fe80::1 2001:db8:1:2:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[1080]}" 'fe80::1 2001:db8:1:2:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[1090]}" 'fe80::1 2001:db8:1:3:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[1101]}" 'fe80::2 2001:db8:1:2:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[2080]}" 'fe80::1 2001:db8:1:2:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[2090]}" 'fe80::1 2001:db8:1:3:fd02::'
  expect_streq "$primary_ip_from_br" '2001:db8:1:2::2bc0'
}

test_br_legacy_failover() {
  reset_state
  # Legacy peer metric beats local cached fallbacks (1800) while losing to
  # local live uplinks (700/800/900) and encoded live head routes (1070..1099).
  (( GBMC_ROUTE_METRIC_TRAY_LEGACY > 1099 )) || fail
  (( GBMC_ROUTE_METRIC_TRAY_LEGACY < GBMC_ROUTE_METRIC_FRONT_PANEL + GBMC_ROUTE_METRIC_FALLBACK_OFFSET )) || fail

  gbmc_br_gw_src_ips=(
    [2001:db8:1:2:fd02::]=10
    [2001:db8:1:3:fd02::]=10)

  # Legacy head fe80::1 advertises front /124; a second legacy peer fe80::2
  # advertises its own /124 and an encoded peer fe80::3 advertises a cached
  # fallback (/125 -> 2080).
  change=route action=add
  route='2001:db8:1:2::/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:2::1/124 via fe80::2 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:3::7080/125 via fe80::3 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_br_update
  expect_keys gbmc_br_gw_src_br_installed 1100 1101 2082
  expect_streq "${gbmc_br_gw_src_br_installed[1100]}" 'fe80::1 2001:db8:1:2:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[1101]}" 'fe80::2 2001:db8:1:2:fd02::'
  expect_streq "$primary_ip_from_br" '2001:db8:1:2::'

  # Even if the old legacy /124 is in its grace window, a new legacy /124 from
  # the same gateway immediately supersedes it without touching fe80::2 or fe80::3.
  change=route action=del
  route='2001:db8:1:2::/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  expect_keys gbmc_br_gw_src_br_gone '2001:db8:1:2::/124'

  change=route action=add
  route='2001:db8:1:3:fd01::/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  expect_keys gbmc_br_gw_src_br_routes '2001:db8:1:3:fd01::/124' '2001:db8:1:2::1/124' '2001:db8:1:3::7080/125'
  expect_keys gbmc_br_gw_src_br_gone
  gbmc_br_gw_src_br_update
  expect_keys gbmc_br_gw_src_br_installed 1100 1101 2082
  expect_streq "${gbmc_br_gw_src_br_installed[1100]}" 'fe80::1 2001:db8:1:3:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[1101]}" 'fe80::2 2001:db8:1:2:fd02::'
  expect_streq "$primary_ip_from_br" '2001:db8:1:3:fd01::'

  # When the stale legacy /124 finally expires in the kernel, its del event is ignored.
  change=route action=del
  route='2001:db8:1:2::/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  expect_keys gbmc_br_gw_src_br_routes '2001:db8:1:3:fd01::/124' '2001:db8:1:2::1/124' '2001:db8:1:3::7080/125'
  expect_keys gbmc_br_gw_src_br_gone

  # Encoded live peer (1070) still wins primary_ip_from_br over legacy peers (1100).
  change=route action=add
  route='2001:db8:1:2::2bc0/125 via fe80::3 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_br_update
  expect_streq "$primary_ip_from_br" '2001:db8:1:2::2bc0'
}

test_br_legacy_slaac_route() {
  reset_state
  local head_front='2001:db8:1:2::/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  local head_ncsi='2001:db8:1:3:fd01::/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  local slaac='2001:db8:1:2:fd00:1122:3344:5566'
  local conf="$NETD/00-bmc-gbmcbr.network.d/75-gw-src-slaac.conf"
  local conf_alt="$NETD/-bmc-gbmcbr.network.d/75-gw-src-slaac.conf"
  local wd="$NETD/00-bmc-gbmcbr.network.d/45-withdrawn-IPv6RoutePrefix-${slaac}_128.conf"
  local want_conf=$'[IPv6RoutePrefix]\nRoute='"$slaac"$'/128\nLifetimeSec=120\n'
  local cur=

  # A tray with only a SLAAC address in the legacy head's advertised /64 keeps
  # using that SLAAC source and advertises a /128 RA route back to it.
  gbmc_br_gw_src_ips=(
    ["$slaac"]=15
    [2001:db8:1:3:fd02::]=10)
  change=route action=add route="$head_front"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_br_update
  expect_keys gbmc_br_gw_src_br_installed 1100
  expect_streq "${gbmc_br_gw_src_br_installed[1100]}" "fe80::1 $slaac"
  expect_keys gbmc_br_gw_src_br_slaac_cur "$slaac"
  IFS= read -r -d '' cur <"$conf" || true
  expect_streq "$cur" "$want_conf"
  IFS= read -r -d '' cur <"$conf_alt" || true
  expect_streq "$cur" "$want_conf"
  [ ! -e "$wd" ] || fail

  # Switching the legacy head to a prefix where we have a non-SLAAC address
  # removes and withdraws the /128 RA route.
  change=route action=add route="$head_ncsi"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_br_update
  expect_keys gbmc_br_gw_src_br_installed 1100
  expect_streq "${gbmc_br_gw_src_br_installed[1100]}" 'fe80::1 2001:db8:1:3:fd02::'
  expect_keys gbmc_br_gw_src_br_slaac_cur
  [ ! -e "$conf" ] || fail
  [ ! -e "$conf_alt" ] || fail
  [ -e "$wd" ] || fail

  # Switching back to the SLAAC prefix re-advertises /128 and clears withdrawal.
  change=route action=add route="$head_front"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_br_update
  expect_keys gbmc_br_gw_src_br_slaac_cur "$slaac"
  [ -e "$conf" ] || fail
  [ ! -e "$wd" ] || fail

  # A restart picks up the previously advertised /128 and withdraws it if the
  # head has upgraded to encoded /125 routes.
  gbmc_br_gw_src_br_slaac_cur=()
  gbmc_br_gw_src_br_slaac_load
  expect_keys gbmc_br_gw_src_br_slaac_cur "$slaac"
  gbmc_br_gw_src_br_routes=([2001:db8:1:2::3200/125]=fe80::1)
  gbmc_br_gw_src_br_update
  expect_keys gbmc_br_gw_src_br_installed 1080
  expect_streq "${gbmc_br_gw_src_br_installed[1080]}" "fe80::1 $slaac"
  expect_keys gbmc_br_gw_src_br_slaac_cur
  [ ! -e "$conf" ] || fail
  [ -e "$wd" ] || fail
}

test_slaac_vs_non_slaac_pref() {
  reset_state
  local route='default via fe80::1 dev front0 metric 800 onlink pref medium'
  local dyn=$'[Route]\nGateway=fe80::1\nGatewayOnLink=true\nMetric=800\n'
  write_gw_conf front0 10-gateway-dyn.conf "$dyn"
  local slaac='2001:db8:1:2:fd00:1122:3344:5566'
  local nonslaac='2001:db8:1:2:fd02::1'

  # Non-SLAAC is always preferred over :fd00: SLAAC even if SLAAC has lower metric
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_ips=(["$slaac"]=15 ["$nonslaac"]=15)
  mock_route_get=(
    ["$slaac"]="2000:: from $slaac via fe80::1 dev front0 metric 700"
    ["$nonslaac"]="2000:: from $nonslaac via fe80::1 dev front0 metric 800")
  gbmc_br_gw_src_update
  [[ ${ip_calls[*]} == *"route change $route src $nonslaac proto static"* ]] || fail

  # SLAAC is still usable as fallback when no non-SLAAC address is available
  reset_state
  write_gw_conf front0 10-gateway-dyn.conf "$dyn"
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_ips=(["$slaac"]=15)
  mock_route_get=(["$slaac"]="2000:: from $slaac via fe80::1 dev front0 metric 800")
  gbmc_br_gw_src_update
  [[ ${ip_calls[*]} == *"route change $route src $slaac proto static"* ]] || fail

  # Pending deleted RA SLAAC addresses are ignored before [ADDR] Deleted arrives
  reset_state
  write_gw_conf front0 10-gateway-dyn.conf "$dyn"
  mkdir -p "$RUN/ncsi-ips"
  echo 2001:db8:0:9:fd01:: >"$RUN/ncsi-ips/ncsi0"
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_ips=(["$slaac"]=15 [2001:db8:0:9:fd01::]=9)
  gbmc_br_from_ra_del_addrs=(["$slaac"]=1)
  mock_route_get=(
    ["$slaac"]="2000:: from $slaac via fe80::1 dev front0 metric 800"
    [2001:db8:0:9:fd01::]='2000:: from 2001:db8:0:9:fd01:: via fe80::2 dev ncsi0 metric 900')
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled "$route"

  # And when it is the only address on gbmcbr, it is ignored without disabling the route
  reset_state
  write_gw_conf front0 10-gateway-dyn.conf "$dyn"
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_ips=(["$slaac"]=15)
  gbmc_br_from_ra_del_addrs=(["$slaac"]=1)
  mock_route_get=(["$slaac"]="2000:: from $slaac via fe80::1 dev front0 metric 800")
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled
  expect_streq "${ip_calls[*]}" ''

  # Bridge tray source selection also prefers non-SLAAC over SLAAC, with fallback
  reset_state
  local src=
  gbmc_br_gw_src_ips=([2001:db8:1:2:fd00::]=8 ["$nonslaac"]=15)
  gbmc_br_gw_src_br_src src 2001:db8:1:2::3200 || fail
  expect_streq "$src" "$nonslaac"
  gbmc_br_gw_src_ips=(["$slaac"]=15)
  gbmc_br_gw_src_br_src src 2001:db8:1:2::3200 || fail
  expect_streq "$src" "$slaac"
  gbmc_br_from_ra_del_addrs=(["$slaac"]=1)
  expect_err 1 gbmc_br_gw_src_br_src src 2001:db8:1:2::3200

  # OOB <pfx>::'s own <pfx>:fd00:<eui48> is not mistaken for an NCSI address
  reset_state
  local saved_if="$gbmc_br_gw_src_ncsi_if" nic=
  gbmc_br_gw_src_ncsi_if=ncsi0
  gbmc_br_gw_src_ips=([2001:db8:0:1::]=5 [2001:db8:0:1:fd00:1122:3344:5566]=15)
  expect_err 1 gbmc_br_gw_src_nic_dev nic 2001:db8:0:1:fd00:1122:3344:5566
  gbmc_br_gw_src_nic_dev nic 2001:db8:0:9:fd01::1 || fail
  expect_streq "$nic" ncsi0
  gbmc_br_gw_src_ncsi_if="$saved_if"

  # Late /run/ncsi-ips/<intf> registration + [ADDR] add re-enables a disabled
  # USB NCSI route whose /128 was already present on gbmcbr from persisted IP
  reset_state
  local usb_route='default via fe80::2 dev enu1u1 metric 900 onlink pref medium'
  write_gw_conf enu1u1 10-gateway-dyn.conf $'[Route]\nGateway=fe80::2\nGatewayOnLink=true\nMetric=900\n'
  gbmc_br_gw_src_routes=(["$usb_route"]=1)
  gbmc_br_gw_src_ips=([2001:db8:0:9:fd01::]=9)
  mkdir -p "$RUN/ncsi-ips"
  echo 2001:db8:0:1:fd01:: >"$RUN/ncsi-ips/eth0"
  mock_route_get=([2001:db8:0:9:fd01::]='2000:: from 2001:db8:0:9:fd01:: via fe80::1 dev eth0 metric 900')
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled "$usb_route"

  echo 2001:db8:0:9:fd01:: >"$RUN/ncsi-ips/enu1u1"
  mock_route_get=([2001:db8:0:9:fd01::]='2000:: from 2001:db8:0:9:fd01:: via fe80::2 dev enu1u1 metric 512')
  change=addr action=add intf=gbmcbr scope=global fam=inet6 flags='' ip=2001:db8:0:9:fd01::
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled
  [[ ${ip_calls[*]} == *"route replace $usb_route src 2001:db8:0:9:fd01:: proto static"* ]] || fail
}

test_self_slaac_emission() {
  reset_state
  local conf="$NETD/00-bmc-gbmcbr.network.d/65-ra-addrs.conf"
  local slaac='2001:db8:1:2:fd00:aabb:ccdd:eeff'

  # Stale 65-ra-addrs.conf from a previous instance is cleaned up on init
  write_gw_conf gbmcbr 65-ra-addrs.conf $'[Address]\nAddress=2001:db8:9:9:fd00:aabb:ccdd:eeff/80\n'
  change=link action=add intf=gbmcbr mac=aa:bb:cc:dd:ee:ff
  gbmc_br_from_ra_hook
  change=init
  gbmc_br_from_ra_hook
  change=defer
  gbmc_br_from_ra_hook
  [[ ${ip_calls[*]} == *'addr del 2001:db8:9:9:fd00:aabb:ccdd:eeff/80 dev gbmcbr'* ]] || fail
  expect_streq "${gbmc_br_from_ra_del_addrs[2001:db8:9:9:fd00:aabb:ccdd:eeff]-}" 1

  # Adding our own /128 emits our own :fd00:<eui48>/80 without needing a peer RA
  ip_calls=()
  change=addr action=add intf=gbmcbr scope=global fam=inet6 flags='' ip=2001:db8:1:2:fd01::
  gbmc_br_from_ra_hook
  change=defer
  gbmc_br_from_ra_hook
  local cur=
  IFS= read -r -d '' cur <"$conf" || true
  [[ $cur == *'RouterDenyList=fe80::a8bb:ccff:fedd:eeff'* ]] || fail
  [[ $cur == *"Address=$slaac/80"* ]] || fail
  [[ $cur != *'From=2001:db8:1:2:fd00::/80'* ]] || fail
  [[ ${ip_calls[*]} == *"addr replace $slaac/80 dev gbmcbr noprefixroute nodad"* ]] || fail

  # Even if a peer RA echoes the same /80, our own prefix stays eligible on front0
  local route='default via fe80::1 dev front0 metric 800 onlink pref medium'
  write_gw_conf front0 10-gateway-dyn.conf $'[Route]\nGateway=fe80::1\nGatewayOnLink=true\nMetric=800\n'
  gbmc_br_from_ra_pfxs=([2001:db8:1:2:fd00::/80]=1)
  gbmc_br_gw_src_routes=(["$route"]=1)
  gbmc_br_gw_src_ips=(["$slaac"]=15)
  mock_route_get=(["$slaac"]="2000:: from $slaac via fe80::1 dev front0 metric 800")
  gbmc_br_gw_src_update
  [[ ${ip_calls[*]} == *"route change $route src $slaac proto static"* ]] || fail

  # Expiring the peer RA keeps the SLAAC address while our /128 still exists
  ip_calls=()
  change=route action=del route='2001:db8:1:2:fd00::/80 dev gbmcbr proto ra metric 1024'
  gbmc_br_from_ra_hook
  MOCK_NOW=$(( MOCK_NOW + GBMC_BR_RA_GRACE ))
  change=timer timer=from-ra-addr
  gbmc_br_from_ra_hook
  expect_keys gbmc_br_from_ra_pfxs
  IFS= read -r -d '' cur <"$conf" || true
  [[ $cur == *"Address=$slaac/80"* ]] || fail
  [[ ${ip_calls[*]} != *"addr del $slaac/80"* ]] || fail

  # Deleting our /128 prunes the SLAAC address and marks it in del_addrs until [ADDR] del
  change=addr action=del intf=gbmcbr scope=global fam=inet6 flags='' ip=2001:db8:1:2:fd01::
  gbmc_br_from_ra_hook
  change=defer
  gbmc_br_from_ra_hook
  IFS= read -r -d '' cur <"$conf" || true
  [[ $cur != *"Address=$slaac/80"* ]] || fail
  [[ ${ip_calls[*]} == *"addr del $slaac/80 dev gbmcbr"* ]] || fail
  expect_streq "${gbmc_br_from_ra_del_addrs["$slaac"]-}" 1
  change=addr action=del intf=gbmcbr scope=global fam=inet6 flags='' ip="$slaac"
  gbmc_br_from_ra_hook
  expect_streq "${gbmc_br_from_ra_del_addrs["$slaac"]-unset}" unset
}

test_runtime_ip_dedup_and_prune() {
  reset_state
  local dir="$NETD/00-bmc-gbmcbr.network.d"

  # Shared :fd00::/80 stateless prefix is only emitted in the first slot
  gbmc_br_set_ip 2001:db8:1:2:fd01:: 2001:db8:1:2:fd02:: || fail
  local c_static='' c_alt0=''
  IFS= read -r -d '' c_static <"$dir/50-ip-static.conf" || true
  IFS= read -r -d '' c_alt0 <"$dir/50-ip-alt0.conf" || true
  [[ $c_static == *'Address=2001:db8:1:2:fd01::/128'* ]] || fail
  [[ $c_static == *'Prefix=2001:db8:1:2:fd00::/80'* ]] || fail
  [[ $c_alt0 == *'Address=2001:db8:1:2:fd02::/128'* ]] || fail
  [[ $c_alt0 != *'Prefix=2001:db8:1:2:fd00::/80'* ]] || fail

  # Duplicate /128 across ncsi-ra and ONE is suppressed; new ONE IP gets static1
  gbmc_br_set_runtime_ip ncsi-ra 2001:db8:1:2:fd01:: || fail
  [ ! -e "$dir/50-ip-ncsi-ra.conf" ] || fail
  mkdir -p "$RUN/gbmc-br-ips"
  printf '%s\n' 2001:db8:1:2:fd01:: 2001:db8:1:3:: >"$RUN/gbmc-br-ips/one"
  gbmc_br_reload_ips || fail
  [ ! -e "$dir/50-ip-static0.conf" ] || fail
  [ -e "$dir/50-ip-static1.conf" ] || fail

  # Idempotent reload causes zero networkd reloads
  local before_reloads="$mock_reloads"
  gbmc_br_reload_ips || fail
  expect_numeq "$mock_reloads" "$before_reloads"

  # Shrinking ONE prunes static1 and withdraws its prefixes
  printf '%s\n' 2001:db8:1:2:fd01:: >"$RUN/gbmc-br-ips/one"
  gbmc_br_reload_ips || fail
  [ ! -e "$dir/50-ip-static1.conf" ] || fail
  [ -e "$dir/45-withdrawn-IPv6RoutePrefix-2001:db8:1:3::_80.conf" ] || fail
  [ -e "$dir/45-withdrawn-IPv6Prefix-2001:db8:1:3:fd00::_80.conf" ] || fail

  # Clearing static + ONE promotes ncsi-ra seamlessly without withdrawing fd01::/80
  rm -f "$RUN/gbmc-br-ips/one"
  gbmc_br_reload_ips || fail
  gbmc_br_set_ip '' || fail
  [ ! -e "$dir/50-ip-static.conf" ] || fail
  [ ! -e "$dir/50-ip-alt0.conf" ] || fail
  [ -e "$dir/50-ip-ncsi-ra.conf" ] || fail
  [ ! -e "$dir/45-withdrawn-IPv6RoutePrefix-2001:db8:1:2:fd01::_80.conf" ] || fail
}

test_ra_learned_ip_not_advertised() {
  reset_state
  local dir="$NETD/00-bmc-gbmcbr.network.d"
  local wd_pfx="$dir/45-withdrawn-IPv6Prefix-2001:db8:1:2:fd00::_80.conf"
  local wd_rt="$dir/45-withdrawn-IPv6RoutePrefix-2001:db8:1:2:fd02::_80.conf"
  local c=''

  # An address learned from another BMC's RA is runtime-only (never persisted),
  # keeps its own /80 route and the local routes for the stateless prefix, and
  # doesn't advertise that prefix
  gbmc_br_set_runtime_ip gbmcbr-ra 2001:db8:1:2:fd02:: || fail
  [ ! -e "$TEST_DIR/var/gbmc-br-ip" ] || fail
  [ ! -e "$TEST_DIR/var/gbmc-br-ip-ra" ] || fail
  [ ! -e "$RUN/gbmc-br-ip" ] || fail
  IFS= read -r -d '' c <"$dir/50-ip-gbmcbr-ra.conf" || true
  [[ $c == *'Address=2001:db8:1:2:fd02::/128'* ]] || fail
  [[ $c == *'Route=2001:db8:1:2:fd02::/80'* ]] || fail
  [[ $c == *'Destination=2001:db8:1:2:fd00::/80'* ]] || fail
  [[ $c == *'Type=unreachable'* ]] || fail
  [[ $c != *'[IPv6Prefix]'* ]] || fail
  [ ! -e "$wd_pfx" ] || fail

  # Another slot that originates an address in the same prefix advertises it
  gbmc_br_set_runtime_ip ncsi-ra 2001:db8:1:2:fd01:: || fail
  IFS= read -r -d '' c <"$dir/50-ip-ncsi-ra.conf" || true
  [[ $c == *'Prefix=2001:db8:1:2:fd00::/80'* ]] || fail
  [[ $c != *'Type=unreachable'* ]] || fail
  # and stops without withdrawing it, the BMC we learned it from still does
  gbmc_br_set_runtime_ip ncsi-ra || fail
  [ ! -e "$dir/50-ip-ncsi-ra.conf" ] || fail
  [ ! -e "$wd_pfx" ] || fail

  # The same address set by an originated slot (DHCP/static) advertises the
  # prefix and deduplicates gbmcbr-ra; clearing static falls back to gbmcbr-ra
  # without withdrawing the prefix
  gbmc_br_set_ip 2001:db8:1:2:fd02:: || fail
  IFS= read -r -d '' c <"$dir/50-ip-static.conf" || true
  [[ $c == *'Prefix=2001:db8:1:2:fd00::/80'* ]] || fail
  [ ! -e "$dir/50-ip-gbmcbr-ra.conf" ] || fail
  gbmc_br_set_ip '' || fail
  [ ! -e "$dir/50-ip-static.conf" ] || fail
  IFS= read -r -d '' c <"$dir/50-ip-gbmcbr-ra.conf" || true
  [[ $c != *'[IPv6Prefix]'* ]] || fail
  [ ! -e "$wd_pfx" ] || fail

  # While gbmcbr-ra holds the /128, gbmc-br-from-ra keeps the self-emitted
  # SLAAC address even after the peer RA route expires, and prunes it once
  # gbmcbr-ra expires and deletes the /128
  local slaac=2001:db8:1:2:fd00:aabb:ccdd:eeff
  local ra_conf="$dir/65-ra-addrs.conf"
  change=link action=add intf=gbmcbr mac=aa:bb:cc:dd:ee:ff
  gbmc_br_from_ra_hook
  change=init
  gbmc_br_from_ra_hook
  change=addr action=add intf=gbmcbr scope=global fam=inet6 flags='' ip=2001:db8:1:2:fd02::
  gbmc_br_from_ra_hook
  change=defer
  gbmc_br_from_ra_hook
  IFS= read -r -d '' c <"$ra_conf" || true
  [[ $c == *"Address=$slaac/80"* ]] || fail

  # Dropping gbmcbr-ra withdraws only our own /80 route (never the prefix), and
  # deleting the /128 prunes the self-emitted SLAAC address
  ip_calls=()
  gbmc_br_set_runtime_ip gbmcbr-ra '' || fail
  [ ! -e "$dir/50-ip-gbmcbr-ra.conf" ] || fail
  [ -e "$wd_rt" ] || fail
  [ ! -e "$wd_pfx" ] || fail
  change=addr action=del intf=gbmcbr scope=global fam=inet6 flags='' ip=2001:db8:1:2:fd02::
  gbmc_br_from_ra_hook
  change=defer
  gbmc_br_from_ra_hook
  IFS= read -r -d '' c <"$ra_conf" || true
  [[ $c != *"Address=$slaac/80"* ]] || fail
  [[ ${ip_calls[*]} == *"addr del $slaac/80 dev gbmcbr"* ]] || fail
}

test_no_public_ip_keeps_default_routes() {
  local front_dyn=$'[Route]\nGateway=fe80::1\nGatewayOnLink=true\nMetric=800\n'
  local ncsi_dyn=$'[Route]\nGateway=fe80::2\nGatewayOnLink=true\nMetric=900\n'
  local front_rt='default via fe80::1 dev front0 metric 800 onlink pref medium'
  local front_ra='default via fe80::3 dev front0 metric 1024 pref medium'
  local ncsi_rt='default via fe80::2 dev ncsi0 metric 900 onlink pref medium'
  local ncsi_ip='2001:db8:0:1:fd01::'
  local cur=

  # Without any public IP on gbmcbr, keep both gbmc-ra and proto ra default routes
  reset_state
  write_gw_conf front0 10-gateway-dyn.conf "$front_dyn"
  write_gw_conf ncsi0 10-gateway-dyn.conf "$ncsi_dyn"
  gbmc_br_gw_src_routes=(["$front_rt"]=1 ["$front_ra"]=1 ["$ncsi_rt"]=1)
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled
  expect_keys gbmc_br_gw_src_routes "$front_rt" "$front_ra" "$ncsi_rt"
  expect_streq "${ip_calls[*]}" ''
  expect_numeq "$mock_reloads" 0

  # Once gbmcbr gets an NCSI public IP, unaddressed front0 routes are disabled
  mkdir -p "$RUN/ncsi-ips"
  echo "$ncsi_ip" >"$RUN/ncsi-ips/ncsi0"
  gbmc_br_gw_src_ips=(["$ncsi_ip"]=9)
  mock_route_get=(["$ncsi_ip"]="2000:: from $ncsi_ip via fe80::2 dev ncsi0 metric 900")
  mkdir -p "$RUN"
  echo "$ncsi_ip" >"$RUN/gbmc-br-ip"
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled "$front_rt" "$front_ra"
  [[ ${ip_calls[*]} == *"route del $front_rt"* ]] || fail
  [[ ${ip_calls[*]} == *"route del $front_ra"* ]] || fail
  [[ ${ip_calls[*]} == *"route change $ncsi_rt src $ncsi_ip proto static"* ]] || fail
  expect_streq "${gbmc_br_gw_src_conf["ncsi0 700"]-}" "fe80::2 $ncsi_ip"
  [ -e "$RUN/gbmc-net-route-src/ncsi0/900" ] || fail

  # Removing the last public IP restores configured disabled routes without src,
  # drops unconfigured disabled routes, and clears primary route + PreferredSource
  ip_calls=()
  gbmc_br_gw_src_routes=(
    ["$front_rt"]=1
    ["$front_ra"]=1
    ["default via fe80::2 dev ncsi0 src $ncsi_ip metric 900 onlink pref medium"]=1)
  change=addr action=del intf=gbmcbr scope=global fam=inet6 flags='' ip="$ncsi_ip"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled
  expect_keys gbmc_br_gw_src_routes "$ncsi_rt"
  expect_keys gbmc_br_gw_src_conf
  [[ ${ip_calls[*]} == *"route replace $front_rt proto static"* ]] || fail
  [[ ${ip_calls[*]} != *"route replace $front_ra"* ]] || fail
  [[ ${ip_calls[*]} != *"route del $ncsi_rt"* ]] || fail
  [[ ${ip_calls[*]} == *"-6 route del default via fe80::2 dev ncsi0 metric 700"* ]] || fail
  [ ! -e "$RUN/gbmc-net-route-src/ncsi0/900" ] || fail
  IFS= read -r -d '' cur <"$NETD/-bmc-ncsi0.network.d/10-gateway-dyn.conf" || true
  expect_streq "$cur" "$ncsi_dyn"

  # A disabled route whose drop-in was removed is not restored when last IP goes away
  reset_state
  gbmc_br_gw_src_routes=(["$front_rt"]=1)
  gbmc_br_gw_src_disabled=(["$front_rt"]=1)
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled
  expect_keys gbmc_br_gw_src_routes
  expect_streq "${ip_calls[*]}" ''

  # When the last IP is pending deletion and a route still carries src, strip src
  # and clear primary route / PreferredSource without deleting the route
  reset_state
  local slaac='2001:db8:1:2:fd00:1122:3344:5566'
  write_gw_conf front0 10-gateway-dyn.conf "${front_dyn}PreferredSource=$slaac"$'\n'
  mkdir -p "$RUN/gbmc-net-route-src/front0"
  printf 'fe80::1 %s\n' "$slaac" >"$RUN/gbmc-net-route-src/front0/800"
  gbmc_br_gw_src_conf=(["front0 700"]="fe80::1 $slaac")
  gbmc_br_gw_src_routes=(
    ["default via fe80::1 dev front0 src $slaac metric 800 onlink pref medium"]=1)
  gbmc_br_gw_src_ips=(["$slaac"]=15)
  gbmc_br_from_ra_del_addrs=(["$slaac"]=1)
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_disabled
  expect_keys gbmc_br_gw_src_routes
  expect_keys gbmc_br_gw_src_conf
  [[ ${ip_calls[*]} == *"route change $front_rt proto static"* ]] || fail
  [[ ${ip_calls[*]} != *"route del $front_rt"* ]] || fail
  [[ ${ip_calls[*]} == *"-6 route del default via fe80::1 dev front0 metric 700"* ]] || fail
  [ ! -e "$RUN/gbmc-net-route-src/front0/800" ] || fail
  IFS= read -r -d '' cur <"$NETD/-bmc-front0.network.d/10-gateway-dyn.conf" || true
  expect_streq "$cur" "$front_dyn"
}

test_paired_route_del_add_keeps_primary() {
  reset_state
  local front_ip='2001:db8:1:2::'
  local front_rt="default via fe80::1 dev front0 src $front_ip metric 800 onlink pref medium"
  local front_conf="$NETD/-bmc-front0.network.d/75-gw-src.conf"
  mkdir -p "$RUN"
  echo "$front_ip" >"$RUN/gbmc-br-ip"
  gbmc_br_gw_src_ips=(["$front_ip"]=7)
  mock_route_get=(["$front_ip"]="2000:: from $front_ip via fe80::1 dev front0 metric 800")
  gbmc_br_gw_src_routes=(["$front_rt"]=1)
  gbmc_br_gw_defgw=1
  local kernel_rt="default via fe80::1 dev front0 proto static src $front_ip metric 800 pref medium"
  mock_defaults=("$kernel_rt")
  gbmc_br_gw_src_update
  [ -e "$front_conf" ] || fail
  mock_defaults=("${kernel_rt/metric 800/metric 700}" "$kernel_rt")

  # networkd removes and re-adds the uplink route when it reconfigures the
  # interface. The update can run between the two events, seconds apart when
  # the events are backed up, while the kernel has long had the route back.
  # That must not drop metric 700, its drop-in, or reload networkd.
  local reloads_before="$mock_reloads"
  ip_calls=()
  change=route action=del route="$front_rt"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_update
  expect_streq "${gbmc_br_gw_src_conf["front0 700"]-}" "fe80::1 $front_ip"
  change=route action=add route="$front_rt"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_update
  expect_numeq "$mock_reloads" "$reloads_before"
  expect_streq "${ip_calls[*]}" ''
  expect_streq "${gbmc_br_gw_src_conf["front0 700"]-}" "fe80::1 $front_ip"
  [ -e "$front_conf" ] || fail

  # Only a linkdown uplink route left in kernel: treated as gone
  mock_defaults=("$kernel_rt linkdown")
  ip_calls=()
  change=route action=del route="$front_rt"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_conf
  [ ! -e "$front_conf" ] || fail
  [[ ${ip_calls[*]} == *"-6 route del default via fe80::1 dev front0 metric 700"* ]] || fail

  # Re-install primary, then leave only the cached fallback route: really gone
  mock_defaults=("$kernel_rt")
  change=route action=add route="$front_rt"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_update
  expect_streq "${gbmc_br_gw_src_conf["front0 700"]-}" "fe80::1 $front_ip"

  mock_defaults=("${kernel_rt/metric 800/metric 1800}")
  ip_calls=()
  change=route action=del route="$front_rt"
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_conf
  [ ! -e "$front_conf" ] || fail
  [[ ${ip_calls[*]} == *"-6 route del default via fe80::1 dev front0 metric 700"* ]] || fail
}

test_conf_check_skips_dead_and_linkdown() {
  reset_state
  local front_ip='2001:db8:1:2::'
  local pri_rt="default via fe80::1 dev front0 proto static src $front_ip metric 700 onlink pref medium"
  gbmc_br_gw_src_conf=(["front0 700"]="fe80::1 $front_ip")
  mkdir -p "$TEST_DIR/sys/class/net/front0"
  echo '0x1003' >"$TEST_DIR/sys/class/net/front0/flags"

  # Live delete on an UP interface restores the route
  ip_calls=()
  gbmc_br_gw_src_conf_check del "$pri_rt" || fail
  [[ ${ip_calls[*]} == *"-6 route replace default via fe80::1 dev front0 onlink src $front_ip metric 700 proto static"* ]] || fail

  # Dead or linkdown delete events must not restore even when IFF_UP is set
  ip_calls=()
  gbmc_br_gw_src_conf_check del "$pri_rt dead onlink linkdown" || fail
  expect_streq "${ip_calls[*]}" ''

  ip_calls=()
  gbmc_br_gw_src_conf_check del "${pri_rt/ onlink / linkdown }" || fail
  expect_streq "${ip_calls[*]}" ''

  # Linkdown add without matching src is also ignored, while live add restores
  ip_calls=()
  gbmc_br_gw_src_conf_check add 'default via fe80::1 dev front0 proto static metric 700 linkdown pref medium' || fail
  expect_streq "${ip_calls[*]}" ''

  ip_calls=()
  gbmc_br_gw_src_conf_check add 'default via fe80::1 dev front0 proto static metric 700 pref medium' || fail
  [[ ${ip_calls[*]} == *"-6 route replace default via fe80::1 dev front0 onlink src $front_ip metric 700 proto static"* ]] || fail

  # Admin-down interface skips restore even without dead/linkdown flags
  echo '0x1002' >"$TEST_DIR/sys/class/net/front0/flags"
  ip_calls=()
  gbmc_br_gw_src_conf_check del "$pri_rt" || fail
  expect_streq "${ip_calls[*]}" ''
}

test_primary_survives_update_before_own_route_event() {
  reset_state
  local front_ip='2001:db8:1:2::'
  local front_rt='default via fe80::1 dev front0 metric 800 onlink pref medium'
  local front_conf="$NETD/-bmc-front0.network.d/75-gw-src.conf"
  mkdir -p "$RUN"
  echo "$front_ip" >"$RUN/gbmc-br-ip"
  gbmc_br_gw_src_ips=(["$front_ip"]=7)
  mock_route_get=(["$front_ip"]="2000:: from $front_ip via fe80::1 dev front0 metric 800")
  gbmc_br_gw_src_routes=(["$front_rt"]=1)
  gbmc_br_gw_defgw=1
  # What the kernel holds once the update below set the source
  mock_defaults=("default via fe80::1 dev front0 proto static src $front_ip metric 800 pref medium")
  # Setting the source drops the route until the event for the change is read
  gbmc_br_gw_src_update
  expect_keys gbmc_br_gw_src_routes
  expect_streq "${gbmc_br_gw_src_conf["front0 700"]-}" "fe80::1 $front_ip"

  # Another event gets its update in first
  local reloads_before="$mock_reloads"
  gbmc_br_gw_src_update
  expect_numeq "$mock_reloads" "$reloads_before"
  expect_streq "${gbmc_br_gw_src_conf["front0 700"]-}" "fe80::1 $front_ip"
  [ -e "$front_conf" ] || fail
}

test_adv_update_reconciles_missing_primary() {
  reset_state
  local front_ip='2001:db8:1:2::'
  local front_conf="$NETD/-bmc-front0.network.d/75-gw-src.conf"
  local live_800="default via fe80::1 dev front0 proto static src $front_ip metric 800 pref medium"
  local live_900="default via fe80::2 dev ncsi0 proto static src $front_ip metric 900 pref medium"
  mkdir -p "$RUN"
  echo "$front_ip" >"$RUN/gbmc-br-ip"
  gbmc_br_gw_src_ips=(["$front_ip"]=7)
  gbmc_br_gw_src_adv_cur=(["2001:db8:1:2::2bc0/125"]=1 ["2001:db8:1:2::3200/125"]=1 ["2001:db8:1:2::10/124"]=1)
  gbmc_br_gw_src_adv_gone=(["2001:db8:1:2::2bc0/125"]=100)

  # Even when gbmc_br_gw_src_routes and gbmc_br_gw_src_conf are empty (e.g.
  # metric 700 was dropped mid-reconfigure), adv_update restores metric 700
  # from the lowest live uplink route sourced from primary_ip before
  # withdrawing ::2bc0/125.
  mock_defaults=("$live_900" "$live_800")
  ip_calls=()
  gbmc_br_gw_src_adv_update
  expect_streq "${gbmc_br_gw_src_conf["front0 700"]-}" "fe80::1 $front_ip"
  [ -e "$front_conf" ] || fail
  [[ ${ip_calls[*]} == *"-6 route replace default via fe80::1 dev front0 onlink src $front_ip metric 700 proto static"* ]] || fail
  [[ -n ${gbmc_br_gw_src_adv_cur["2001:db8:1:2::2bc0/125"]-} ]] || fail
  expect_keys gbmc_br_gw_src_adv_gone

  # When gbmc_br_gw_src_conf already has a stale entry (e.g. a dead/linkdown
  # delete was skipped) and the kernel lacks metric 700, adv_update reinstalls
  # the kernel route without rewriting 75-gw-src.conf or reloading networkd.
  local reloads_before="$mock_reloads"
  ip_calls=()
  gbmc_br_gw_src_adv_update
  expect_numeq "$mock_reloads" "$reloads_before"
  [[ ${ip_calls[*]} == *"-6 route replace default via fe80::1 dev front0 onlink src $front_ip metric 700 proto static"* ]] || fail

  # When metric 700 is already present in the kernel, do nothing.
  mock_defaults=("default via fe80::1 dev front0 proto static src $front_ip metric 700 pref medium" "$live_800")
  ip_calls=()
  gbmc_br_gw_src_adv_update
  expect_streq "${ip_calls[*]}" ''

  # Linkdown, fallback (>1536), or pending-delete primary_ip must not restore 700.
  gbmc_br_gw_src_conf=()
  rm -f "$front_conf"
  mock_defaults=("$live_800 linkdown" "${live_800/metric 800/metric 1800}")
  ip_calls=()
  gbmc_br_gw_src_adv_update
  expect_keys gbmc_br_gw_src_conf
  expect_streq "${ip_calls[*]}" ''

  mock_defaults=("$live_800")
  gbmc_br_from_ra_del_addrs=(["$front_ip"]=1)
  ip_calls=()
  gbmc_br_gw_src_adv_update
  expect_keys gbmc_br_gw_src_conf
  expect_streq "${ip_calls[*]}" ''
}

test_adv_125_and_marked_124() {
  reset_state
  local conf="$NETD/00-bmc-gbmcbr.network.d/70-ip-hybrid-route.conf"
  local wd_front124="$NETD/00-bmc-gbmcbr.network.d/45-withdrawn-IPv6RoutePrefix-2001:db8:1:2::10_124.conf"
  local wd_ncsi124="$NETD/00-bmc-gbmcbr.network.d/45-withdrawn-IPv6RoutePrefix-2001:db8:1:3::10_124.conf"
  local pri='default via fe80::1 dev front0 proto static src 2001:db8:1:2:: metric 700 pref medium'
  local front_live='default via fe80::1 dev front0 proto static src 2001:db8:1:2:: metric 800 pref medium'
  local ncsi_live='default via fe80::2 dev ncsi0 proto static src 2001:db8:1:3:fd01:: metric 900 pref medium'
  local front_fb='default via fe80::1 dev front0 proto static src 2001:db8:1:2:: metric 1800 pref medium'
  local ncsi_fb='default via fe80::2 dev ncsi0 proto static src 2001:db8:1:3:fd01:: metric 1900 pref medium'
  gbmc_br_gw_src_ips=([2001:db8:1:2::]=7 [2001:db8:1:3:fd01::]=9)

  # Live front, live NCSI, primary and both fallbacks advertise five /125s
  # and exactly one marked /124 for the lowest-metric route (front /64).
  mock_defaults=("$pri" "$front_live" "$ncsi_live" "$front_fb" "$ncsi_fb")
  gbmc_br_gw_src_adv_update
  expect_keys gbmc_br_gw_src_adv_cur \
    2001:db8:1:2::2bc0/125 2001:db8:1:2::3200/125 2001:db8:1:3::3840/125 \
    2001:db8:1:2::7080/125 2001:db8:1:3::76c0/125 2001:db8:1:2::10/124
  [ -e "$conf" ] || fail

  # Front goes away transiently: within grace the /124 does not change.
  local reloads_before="$mock_reloads"
  mock_defaults=("$ncsi_live" "$front_fb" "$ncsi_fb")
  gbmc_br_gw_src_adv_update
  expect_numeq "$mock_reloads" "$reloads_before"
  expect_keys gbmc_br_gw_src_adv_cur \
    2001:db8:1:2::2bc0/125 2001:db8:1:2::3200/125 2001:db8:1:3::3840/125 \
    2001:db8:1:2::7080/125 2001:db8:1:3::76c0/125 2001:db8:1:2::10/124
  [ ! -e "$wd_front124" ] || fail

  # After grace expires, the /124 moves to the NCSI /64 and the old /124 is
  # withdrawn immediately in the same update.
  MOCK_NOW=$(( MOCK_NOW + GBMC_BR_RA_GRACE ))
  gbmc_br_gw_src_adv_update
  expect_keys gbmc_br_gw_src_adv_cur \
    2001:db8:1:3::3840/125 2001:db8:1:2::7080/125 2001:db8:1:3::76c0/125 \
    2001:db8:1:3::10/124
  [ -e "$wd_front124" ] || fail
  [ ! -e "$wd_ncsi124" ] || fail

  # Restore front, then mark front linkdown: /124 moves without waiting for grace.
  mock_defaults=("$pri" "$front_live" "$ncsi_live" "$front_fb" "$ncsi_fb")
  gbmc_br_gw_src_adv_update
  [ ! -e "$wd_front124" ] || fail
  [ -e "$wd_ncsi124" ] || fail
  mock_defaults=(
    "${pri/ pref medium/ linkdown pref medium}"
    "${front_live/ pref medium/ linkdown pref medium}"
    "$ncsi_live"
    "${front_fb/ pref medium/ linkdown pref medium}"
    "$ncsi_fb")
  gbmc_br_gw_src_adv_update
  expect_keys gbmc_br_gw_src_adv_cur \
    2001:db8:1:3::3840/125 2001:db8:1:3::76c0/125 2001:db8:1:3::10/124
  [ -e "$wd_front124" ] || fail
  [ ! -e "$wd_ncsi124" ] || fail

  # No live uplink: /124 follows the 1800 fallback and both fallback /125s stay advertised.
  mock_defaults=("$front_fb" "$ncsi_fb")
  MOCK_NOW=$(( MOCK_NOW + GBMC_BR_RA_GRACE ))
  gbmc_br_gw_src_adv_update
  MOCK_NOW=$(( MOCK_NOW + GBMC_BR_RA_GRACE ))
  gbmc_br_gw_src_adv_update
  expect_keys gbmc_br_gw_src_adv_cur \
    2001:db8:1:2::7080/125 2001:db8:1:3::76c0/125 2001:db8:1:2::10/124
  [ ! -e "$wd_front124" ] || fail
  [ -e "$wd_ncsi124" ] || fail

  # Restart with a previous instance's encoded /124s in the conf: they are
  # withdrawn immediately and only the single marked /124 remains.
  local old_conf=$'[IPv6RoutePrefix]\nRoute=2001:db8:1:2::3200/124\nLifetimeSec=120\n'
  old_conf+=$'[IPv6RoutePrefix]\nRoute=2001:db8:1:3::76c0/124\nLifetimeSec=120\n'
  gbmc_br_gw_src_adv_cur=()
  gbmc_br_gw_src_adv_gone=()
  write_gw_conf gbmcbr 70-ip-hybrid-route.conf "$old_conf"
  gbmc_br_gw_src_adv_load
  expect_keys gbmc_br_gw_src_adv_cur 2001:db8:1:2::3200/124 2001:db8:1:3::76c0/124
  mock_defaults=("$front_live" "$ncsi_fb")
  gbmc_br_gw_src_adv_update
  expect_keys gbmc_br_gw_src_adv_cur \
    2001:db8:1:2::3200/125 2001:db8:1:3::76c0/125 2001:db8:1:2::10/124
  [ -e "$NETD/00-bmc-gbmcbr.network.d/45-withdrawn-IPv6RoutePrefix-2001:db8:1:2::3200_124.conf" ] || fail
  [ -e "$NETD/00-bmc-gbmcbr.network.d/45-withdrawn-IPv6RoutePrefix-2001:db8:1:3::76c0_124.conf" ] || fail
}

test_br_marked_124_and_mixed_gateways() {
  reset_state
  local br_conf="$NETD/00-bmc-gbmcbr.network.d/$GBMC_BR_GW_SRC_CONF"
  gbmc_br_gw_src_ips=(
    [2001:db8:1:2:fd02::]=9
    [2001:db8:1:3:fd02::]=9)
  gbmc_br_gw_tables=([fe80::1]=3000 [fe80::2]=3001)
  gbmc_br_table_gws=([3000]=fe80::1 [3001]=fe80::2)

  # Marked /124 add and /123 route events are ignored: map stays empty, no deferral is requested.
  change=route action=add
  route='2001:db8:1:2::10/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:2::3200/123 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  expect_keys gbmc_br_gw_src_br_routes
  expect_numeq "$mock_defers" 0

  # Split order: deferral fires after marked /124 and before /125s arrive.
  # No 1100 route, no gbmcbr drop-in write, no reload.
  local reloads_before="$mock_reloads"
  change=defer
  gbmc_br_gw_src_hook
  expect_keys gbmc_br_gw_src_br_installed
  [ ! -e "$br_conf" ] || fail
  expect_numeq "$mock_reloads" "$reloads_before"

  # Then the /125s arrive (including NCSI fallback 1900 while front is live).
  change=route action=add
  route='2001:db8:1:2::2bc0/125 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:2::3200/125 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:2::7080/125 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:3::76c0/125 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  change=defer
  gbmc_br_gw_src_hook
  expect_keys gbmc_br_gw_src_br_installed 1070 1080 2080 2090
  expect_streq "${gbmc_br_gw_src_br_installed[2090]}" 'fe80::1 2001:db8:1:3:fd02::'
  # Tray keeps From=<ncsi /80> policy rule while head NCSI is fallback-only and front is live.
  local cur=
  IFS= read -r -d '' cur <"$br_conf" || true
  [[ $cur == *'From=2001:db8:1:3:fd02::/80'* ]] || fail
  [[ $cur == *'From=2001:db8:1:2:fd02::/80'* ]] || fail

  # Same gateway downgraded to a legacy head sends an unmarked /124: stored as legacy.
  change=route action=add
  route='2001:db8:1:2::/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  expect_streq "${gbmc_br_gw_src_br_routes[2001:db8:1:2::/124]-}" fe80::1
  gbmc_br_gw_src_br_update
  expect_streq "${gbmc_br_gw_src_br_installed[1100]-}" 'fe80::1 2001:db8:1:2:fd02::'

  # Mixed gateways: unmarked /124 from gateway A (fe80::1) gets 1100 and
  # /125s from gateway B (fe80::2) get 1071..2091 (rank 1).
  reset_state
  gbmc_br_gw_src_ips=(
    [2001:db8:1:2:fd02::]=9
    [2001:db8:1:3:fd02::]=9)
  change=route action=add
  route='2001:db8:1:2::/124 via fe80::1 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:2::10/124 via fe80::2 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:2::2bc0/125 via fe80::2 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:3::3840/125 via fe80::2 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  route='2001:db8:1:3::76c0/125 via fe80::2 dev gbmcbr proto ra metric 1024 pref medium'
  gbmc_br_gw_src_hook
  gbmc_br_gw_src_br_update
  expect_keys gbmc_br_gw_src_br_installed 1100 1071 1091 2091
  expect_streq "${gbmc_br_gw_src_br_installed[1100]}" 'fe80::1 2001:db8:1:2:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[1071]}" 'fe80::2 2001:db8:1:2:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[1091]}" 'fe80::2 2001:db8:1:3:fd02::'
  expect_streq "${gbmc_br_gw_src_br_installed[2091]}" 'fe80::2 2001:db8:1:3:fd02::'
}

main
