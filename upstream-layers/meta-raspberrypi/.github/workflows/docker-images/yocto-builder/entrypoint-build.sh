#!/bin/sh

# SPDX-FileCopyrightText: Andrei Gherzan <andrei.gherzan@huawei.com>
#
# SPDX-License-Identifier: MIT

set -ex

# shellcheck disable=SC1091
. /utils.sh

META_RASPBERRYPI_PATH="/work"

[ -n "$BASE_REF" ] ||
    error "Target branch is needed. Make sure that is set in BASE_REF."
[ -d "$META_RASPBERRYPI_PATH/.git" ] ||
    error "Can't find a git checkout under $META_RASPBERRYPI_PATH ."
[ -n "$MACHINE" ] ||
    error "Machine to be used for build not provided."
[ -n "$IMAGE" ] ||
    error "Image to build not provided."

TEMP_DIR="$(mktemp -d)"
cd "$TEMP_DIR"

REPOS=" \
    https://git.openembedded.org/openembedded-core \
    https://git.openembedded.org/bitbake \
    https://git.yoctoproject.org/meta-yocto \
"
for repo in $REPOS; do
    branch="$BASE_REF"
    # bitbake uses version-numbered branches instead of release names
    case "$repo:$BASE_REF" in
        */bitbake:wrynose) branch="2.18" ;;
    esac
    log "Cloning $repo on branch $branch..."
    git clone --depth 1 --branch "$branch" "$repo"
done

# shellcheck disable=SC1091,SC2240
. ./openembedded-core/oe-init-build-env build

# Build configuration
printf "\n# ------ ci ------\n" >> conf/local.conf
[ -z "$SSTATE_DIR" ] || echo SSTATE_DIR = \""$SSTATE_DIR"\" >> conf/local.conf
# Keep the hash equivalence database next to the sstate it describes so it
# persists across builds. This matches the bitbake-setup default.
[ -z "$SSTATE_DIR" ] || echo BB_HASHSERVE_DB_DIR = \""$SSTATE_DIR"\" >> conf/local.conf
[ -z "$DL_DIR" ] || echo DL_DIR = \""$DL_DIR"\" >> conf/local.conf
[ -z "$DISTRO" ] || echo DISTRO = \""$DISTRO"\" >> conf/local.conf
cat <<EOCONF >>conf/local.conf
BB_NUMBER_THREADS = "6"
PARALLEL_MAKE = "-j 6"
LICENSE_FLAGS_ACCEPTED = "synaptics-killswitch"
EOCONF

# Add the BSP layer
bitbake-layers add-layer "../meta-yocto/meta-poky"
bitbake-layers add-layer "../meta-yocto/meta-yocto-bsp"
bitbake-layers add-layer "$META_RASPBERRYPI_PATH"

# Log configs for debugging purposes
for f in 'conf/local.conf' 'conf/bblayers.conf'; do
    printf "\n------ %s ------\n" "$f"
    cat "$f"
done

# Fire!
MACHINE="$MACHINE" bitbake "$IMAGE"
