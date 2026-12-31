#!/bin/sh

# SPDX-FileCopyrightText: Andrei Gherzan <andrei.gherzan@huawei.com>
#
# SPDX-License-Identifier: MIT

_log() {
	_level="$1"
	_msg="$2"
	echo "[$_level] $_msg"
}

error() {
	_msg="$1"
	_log "ERR" "$1"
	exit 1
}

warn() {
	_msg="$1"
	_log "WRN" "$1"
	exit 1
}

log() {
	_msg="$1"
	_log "LOG" "$1"
}

bitbake_branch() {
	case "$1" in
		master)    printf '%s\n' master ;;
		scarthgap) printf '%s\n' 2.8 ;;
		wrynose)   printf '%s\n' 2.18 ;;
		blacksail) printf '%s\n' 2.20 ;;
		*)         error "No BitBake branch mapping for $1" ;;
	esac
}
