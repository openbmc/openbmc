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
mkdir -p "$TEST_DIR/share/network" || exit

sed_for_test() {
  sed -e "s#/usr/share/#$TEST_DIR/share/#g" \
    "$1" >"$2"
}
sed_for_test "$NET_LIB" "$TEST_DIR/share/network/lib.sh" || exit
sed_for_test "$GBMC_NET_LIB" "$TEST_DIR/share/gbmc-net-lib.sh" || exit
sed_for_test gbmc-br-ula.sh "$TEST_DIR/gbmc-br-ula.sh" || exit

declare -A gbmc_br_ulas=()

reload_ula_sh() {
  unset gbmc_br_ula_lib gbmc_net_lib_init network_init
  gbmc_br_ulas=()
  rm -rf "$TEST_DIR/root"
  mkdir -p "$TEST_DIR/root/run/systemd/network/-bmc-gbmcbr.network.d" \
           "$TEST_DIR/root/run/systemd/network/00-bmc-gbmcbr.network.d" \
           "$TEST_DIR/root/usr/lib/systemd/network"
  GBMC_IP_MONITOR_HOOKS=()
  ip_calls=()
  reload_calls=()
  defer_pending=0
  ip() { ip_calls+=("$*"); }
  gbmc_ip_monitor_defer() { defer_pending=1; }
  # shellcheck source=/dev/null
  source "$TEST_DIR/gbmc-br-ula.sh"
  GBMC_NET_CONF_ROOT="$TEST_DIR/root"
  GBMC_NET_RELOAD_DIR="$TEST_DIR/root/run/gbmc-net-reload"
  GBMC_BR_ULA_CONF_ROOT="$TEST_DIR/root"
  GBMC_BR_ULA_CONFS=(
    "$TEST_DIR/root/run/systemd/network/00-bmc-gbmcbr.network.d/61-ula-ip-monitor.conf"
    "$TEST_DIR/root/run/systemd/network/-bmc-gbmcbr.network.d/61-ula-ip-monitor.conf"
  )
  gbmc_net_networkd_reload() { reload_calls+=("$*"); }
}

flush_defer() {
  (( defer_pending == 1 )) || return 0
  defer_pending=0
  change='defer'
  gbmc_br_ula_hook
}

addr_event() {
  change='addr'
  action="$1"
  intf='gbmcbr'
  fam='inet6'
  ip="$2"
  gbmc_br_ula_hook
}

testDynamicUlaWrittenToMonitorConf() {
  reload_ula_sh
  addr_event add fe80::1234:56ff:fe78:9abc
  expect_numeq "$defer_pending" 1
  flush_defer
  expect_numeq "${#ip_calls[@]}" 1
  expect_streq "${ip_calls[0]}" "addr replace fdb5:481:10ce:0:1234:56ff:fe78:9abc/64 dev gbmcbr nodad"
  [ -f "${GBMC_BR_ULA_CONFS[1]}" ] || fail
  grep -q "Address=fdb5:481:10ce:0:1234:56ff:fe78:9abc/64" "${GBMC_BR_ULA_CONFS[1]}" || fail
  expect_numeq "${#reload_calls[@]}" 1
}

testStaticMacConfig60UlaNotDuplicated() {
  reload_ula_sh
  # gbmc-mac-config writes unshortened fdb5:0481:10ce:0:... into 60-ula.conf
  # before networkd reloads; gbmc-br-ula must still add the address right away
  # via ip addr replace, but must NOT duplicate it into 61-ula-ip-monitor.conf.
  cat >"$TEST_DIR/root/run/systemd/network/-bmc-gbmcbr.network.d/60-ula.conf" <<'EOF'
[Address]
Address=fdb5:0481:10ce:0:42a4:4aff:fe09:2264/64
DuplicateAddressDetection=none
[IPv6AcceptRA]
RouterDenyList=fe80::42a4:4aff:fe09:2264
EOF
  addr_event add fe80::42a4:4aff:fe09:2264
  flush_defer
  expect_numeq "${#ip_calls[@]}" 1
  expect_streq "${ip_calls[0]}" "addr replace fdb5:481:10ce:0:42a4:4aff:fe09:2264/64 dev gbmcbr nodad"
  [ ! -e "${GBMC_BR_ULA_CONFS[0]}" ] || fail
  [ ! -e "${GBMC_BR_ULA_CONFS[1]}" ] || fail
  expect_numeq "${#reload_calls[@]}" 0
}

testTransitionFromRandomMacToStatic60UlaCleansMonitorConf() {
  reload_ula_sh
  # Early boot random MAC gets written to 61-ula-ip-monitor.conf
  addr_event add fe80::a0d5:9dff:fe6c:6fff
  flush_defer
  [ -f "${GBMC_BR_ULA_CONFS[1]}" ] || fail
  addr_event add fdb5:481:10ce:0:a0d5:9dff:fe6c:6fff

  # Then gbmc-mac-config writes 60-ula.conf and changes MAC on gbmcbr
  cat >"$TEST_DIR/root/run/systemd/network/-bmc-gbmcbr.network.d/60-ula.conf" <<'EOF'
[Address]
Address=fdb5:0481:10ce:0:42a4:4aff:fe09:2264/64
DuplicateAddressDetection=none
EOF
  addr_event del fe80::a0d5:9dff:fe6c:6fff
  addr_event add fe80::42a4:4aff:fe09:2264
  flush_defer

  [ ! -e "${GBMC_BR_ULA_CONFS[0]}" ] || fail
  [ ! -e "${GBMC_BR_ULA_CONFS[1]}" ] || fail
}

testStaticBaseNetworkUlaNotDuplicated() {
  reload_ula_sh
  cat >"$TEST_DIR/root/usr/lib/systemd/network/-bmc-gbmcbr.network" <<'EOF'
[Match]
Name=gbmcbr
[Address]
Address=fdb5:0481:10ce:0:0200:ff:fe00:1/64
PreferredLifetime=0
DuplicateAddressDetection=none
EOF
  addr_event add fe80::200:ff:fe00:1
  flush_defer
  [ ! -e "${GBMC_BR_ULA_CONFS[1]}" ] || fail
  expect_numeq "${#reload_calls[@]}" 0
}

main
