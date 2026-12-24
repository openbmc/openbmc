#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

# This file is part of U-Boot verified boot support and is intended to be
# inherited from the u-boot recipe.
#
# The signature procedure requires the user to generate an RSA key and
# certificate in a directory and to define the following variable:
#
#   UBOOT_SIGN_KEYDIR = "/keys/directory"
#   UBOOT_SIGN_KEYNAME = "dev" # key name in keydir (eg. "dev.crt")
#   UBOOT_SIGN_ENABLE = True
#
# As verified boot depends on fitImage generation, following is also required:
#
#   KERNEL_CLASSES += "kernel-fit-extra-artifacts"
#
# The signature support is limited to the use of CONFIG_OF_SEPARATE in U-Boot.
#
# For more details on signature process, please refer to U-Boot documentation.

# We need some variables from u-boot-config
inherit uboot-config
require conf/image-fitimage.conf

# Enable use of a U-Boot fitImage
UBOOT_FITIMAGE_ENABLE ?= False

# Signature activation - this requires UBOOT_FITIMAGE_ENABLE = True
SPL_SIGN_ENABLE ?= False

# Sign the FIT configuration in the SPL signing flow. Configuration
# signatures bind the selected images and boot metadata together.
SPL_SIGN_CONF ?= True

# Legacy compatibility knob for per-image signatures in the SPL FIT path.
# Individual image signatures do not protect the configuration metadata
# which selects and parameterizes the boot images.
# INSECURE, use at your own risk
SPL_SIGN_INDIVIDUAL ?= False

# Default value for deployment filenames.
UBOOT_DTB_IMAGE ?= "u-boot-${MACHINE}-${PV}-${PR}.dtb"
UBOOT_DTB_BINARY ?= "u-boot.dtb"
UBOOT_DTB_SIGNED ?= "${UBOOT_DTB_BINARY}-signed"
UBOOT_DTB_SYMLINK ?= "u-boot-${MACHINE}.dtb"
UBOOT_NODTB_IMAGE ?= "u-boot-nodtb-${MACHINE}-${PV}-${PR}.bin"
UBOOT_NODTB_BINARY ?= "u-boot-nodtb.bin"
UBOOT_NODTB_SYMLINK ?= "u-boot-nodtb-${MACHINE}.bin"
UBOOT_ITS_IMAGE ?= "u-boot-its-${MACHINE}-${PV}-${PR}"
UBOOT_ITS ?= "u-boot.its"
UBOOT_ITS_SYMLINK ?= "u-boot-its-${MACHINE}"
UBOOT_FITIMAGE_IMAGE ?= "u-boot-fitImage-${MACHINE}-${PV}-${PR}"
UBOOT_FITIMAGE_BINARY ?= "u-boot-fitImage"
UBOOT_FITIMAGE_SYMLINK ?= "u-boot-fitImage-${MACHINE}"
SPL_DIR ?= "spl"
SPL_DTB_IMAGE ?= "u-boot-spl-${MACHINE}-${PV}-${PR}.dtb"
# When SPL is not used, set SPL_DTB_BINARY ?= "" to explicitly indicate
# that no SPL DTB should be created or signed.
SPL_DTB_BINARY ?= "u-boot-spl.dtb"
SPL_DTB_SIGNED ?= "${SPL_DTB_BINARY}-signed"
SPL_DTB_SYMLINK ?= "u-boot-spl-${MACHINE}.dtb"
SPL_NODTB_IMAGE ?= "u-boot-spl-nodtb-${MACHINE}-${PV}-${PR}.bin"
SPL_NODTB_BINARY ?= "u-boot-spl-nodtb.bin"
SPL_NODTB_SYMLINK ?= "u-boot-spl-nodtb-${MACHINE}.bin"
# The SPL image as assembled by U-Boot (e.g. "u-boot-spl-dtb.bin"). When set,
# the signed SPL DTB is appended at the same offset U-Boot used, keeping the
# padding it adds behind BSS for SPLs built without SPL_SEPARATE_BSS.
SPL_WITH_DTB_BINARY ?= ""

# U-Boot fitImage description
UBOOT_FIT_DESC ?= "U-Boot fitImage for ${DISTRO_NAME}/${PV}/${MACHINE}"

# Additional mkimage options for the U-Boot fitImage, passed both when
# creating and when signing it, so that an option such as "-E", which places
# the image data after the FIT structure, is kept by mkimage -F
UBOOT_FIT_MKIMAGE_EXTRA_OPTS ?= ""

# U-Boot fitImage Hash Algo
UBOOT_FIT_HASH_ALG ?= "sha256"

# U-Boot fitImage Signature Algo
UBOOT_FIT_SIGN_ALG ?= "rsa3072"

# Generate keys for signing U-Boot fitImage
UBOOT_FIT_GENERATE_KEYS ?= False

# Size of private keys in number of bits
UBOOT_FIT_SIGN_NUMBITS ?= "3072"

# args to openssl genrsa (Default is just the public exponent)
UBOOT_FIT_KEY_GENRSA_ARGS ?= "-F4"

# args to openssl req (Default is -batch for non interactive mode and
# -new for new certificate)
UBOOT_FIT_KEY_REQ_ARGS ?= "-batch -new"

# Standard format for public key certificate
UBOOT_FIT_KEY_SIGN_PKCS ?= "-x509"

# length of address in number of <u32> cells
# ex: 1 32bits address, 2 64bits address
UBOOT_FIT_ADDRESS_CELLS ?= "1"

# ARM Trusted Firmware(ATF) is a reference implementation of secure world
# software for Arm A-Profile architectures, (Armv8-A and Armv7-A), including
# an Exception Level 3 (EL3) Secure Monitor.
UBOOT_FIT_ARM_TRUSTED_FIRMWARE ?= False
UBOOT_FIT_ARM_TRUSTED_FIRMWARE_IMAGE ?= "bl31.bin"

# A Trusted Execution Environment(TEE) is an environment for executing code,
# in which those executing the code can have high levels of trust in the asset
# management of that surrounding environment.
UBOOT_FIT_TEE ?= False
UBOOT_FIT_TEE_IMAGE ?= "tee-raw.bin"

# User specific settings
UBOOT_FIT_USER_SETTINGS ?= ""

# Additional images for the U-Boot fitImage, as a space separated list of
# image node names, like FIT_LOADABLES for the kernel FIT image. Each one is
# described by varflags named after its node, e.g.:
#
#   UBOOT_FIT_LOADABLES = "fw"
#   UBOOT_FIT_LOADABLE_FILENAME[fw] = "fw.bin"
#   UBOOT_FIT_LOADABLE_LOADADDRESS[fw] = "0x80400000"
#   UBOOT_FIT_LOADABLE_ENTRYPOINT[fw] = "0x80400000"
#   UBOOT_FIT_LOADABLE_TYPE[fw] = "firmware"
#   UBOOT_FIT_LOADABLE_ARCH[fw] = "arm64"
#   UBOOT_FIT_LOADABLE_OS[fw] = "elf"
#   UBOOT_FIT_LOADABLE_COMPRESSION[fw] = "none"
#   UBOOT_FIT_LOADABLE_DESCRIPTION[fw] = "Firmware image"
#
# FILENAME and LOADADDRESS are required. FILENAME is absolute or relative to
# the U-Boot build directory, as the images are packed from there rather than
# from DEPLOY_DIR_IMAGE. ENTRYPOINT and OS are left out if not set, TYPE
# defaults to "firmware", ARCH to ${UBOOT_ARCH}, COMPRESSION to "none" and
# DESCRIPTION to "<name> loadable". The nodes get the same hash and signature
# nodes as the class's own.
UBOOT_FIT_LOADABLES ?= ""

# U-Boot fitImage configuration description
UBOOT_FIT_CONF_DESC ?= "Boot with signed U-Boot FIT"

# Sets the firmware property to select the image to boot first.
# If not set, the first entry in "loadables" is used instead.
UBOOT_FIT_CONF_FIRMWARE ?= ""

# Unit name containing a list of users additional binaries to be loaded.
# It is a comma-separated list of strings.
UBOOT_FIT_CONF_USER_LOADABLES ?= ''

# Images from UBOOT_FIT_LOADABLES loaded by the configuration, after its own,
# as a space separated list of node names
UBOOT_FIT_CONF_LOADABLES ?= ""

# Additional configurations for the U-Boot fitImage, written after the
# default one, as a space separated list of configuration node names. Each
# one is described by varflags named after its node:
#   UBOOT_FIT_CONFIGURATION_LOADABLES[name]  images it loads, as a space
#                                            separated list of image node
#                                            names (required)
#   UBOOT_FIT_CONFIGURATION_FIRMWARE[name]   image to boot first, if any
#   UBOOT_FIT_CONFIGURATION_DESCRIPTION[name]
#                                            description, the node name if
#                                            not set
# They are signed like the default configuration.
UBOOT_FIT_CONFIGURATIONS ?= ""

UBOOT_FIT_UBOOT_LOADADDRESS ?= "${UBOOT_LOADADDRESS}"
UBOOT_FIT_UBOOT_ENTRYPOINT ?= "${UBOOT_ENTRYPOINT}"


DEPENDS:append = " ${@'kernel-signing-keys-native' if bb.utils.to_boolean(d.getVar('FIT_GENERATE_KEYS'), False) else ''}"

python() {
    # We need u-boot-tools-native if we're creating a U-Boot fitImage
    sign = d.getBool('UBOOT_SIGN_ENABLE')
    if bb.utils.to_boolean(d.getVar('UBOOT_FITIMAGE_ENABLE'), False) or sign:
        d.appendVar('DEPENDS', " u-boot-tools-native dtc-native")
}

concat_dtb() {
	type="$1"
	binary="$2"

	if [ -e "${UBOOT_DTB_BINARY}" ]; then
		# Signing individual images is not recommended as that
		# makes fitImage susceptible to mix-and-match attack.
		#
		# OE FIT_SIGN_INDIVIDUAL is implemented in an unusual manner,
		# where the resulting signed fitImage contains both signed
		# images and signed configurations. This is redundant. In
		# order to prevent mix-and-match attack, it is sufficient
		# to sign configurations. The FIT_SIGN_INDIVIDUAL = True
		# support is kept to avoid breakage of existing layers, but
		# it is highly recommended to avoid FIT_SIGN_INDIVIDUAL = True,
		# i.e. set FIT_SIGN_INDIVIDUAL = False .
		# Add the public keys of the kernel FIT signing keys to the
		# U-Boot DTB. Only the certificates (<keyname>.crt) are needed.
		if [ "${@d.getBool('FIT_SIGN_INDIVIDUAL')}" = "True" ] ; then
			${UBOOT_FDT_ADD_PUBKEY} \
				-a "${FIT_HASH_ALG},${FIT_SIGN_ALG}" \
				-k "${UBOOT_SIGN_KEYDIR}" \
				-n "${UBOOT_SIGN_IMG_KEYNAME}" \
				-r image \
				"${UBOOT_DTB_BINARY}"
		fi

		${UBOOT_FDT_ADD_PUBKEY} \
			-a "${FIT_HASH_ALG},${FIT_SIGN_ALG}" \
			-k "${UBOOT_SIGN_KEYDIR}" \
			-n "${UBOOT_SIGN_KEYNAME}" \
			-r conf \
			"${UBOOT_DTB_BINARY}"

		cp ${UBOOT_DTB_BINARY} ${UBOOT_DTB_SIGNED}
	fi

	# If we're not using a signed u-boot fit, concatenate SPL w/o DTB & U-Boot DTB
	# with public key (otherwise U-Boot will be packaged by uboot_fitimage_assemble)
	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" != "True" ] ; then
		if [ ! -e "${UBOOT_DTB_BINARY}" ]; then
			bbwarn "Failure while adding public key to u-boot binary. Verified boot won't be available."
			return
		fi

		if [ "x${UBOOT_SUFFIX}" = "ximg" ] || [ "x${UBOOT_SUFFIX}" = "xrom" ]; then
			oe_runmake EXT_DTB="${UBOOT_DTB_SIGNED}" ${UBOOT_MAKE_TARGET}
			if [ -n "${binary}" ]; then
				cp ${binary} ${UBOOT_BINARYNAME}-${type}.${UBOOT_SUFFIX}
			fi
		elif [ -e "${UBOOT_NODTB_BINARY}" ]; then
			if [ -n "${binary}" ]; then
				cat ${UBOOT_NODTB_BINARY} ${UBOOT_DTB_SIGNED} | tee ${binary} > \
					${UBOOT_BINARYNAME}-${type}.${UBOOT_SUFFIX}
			else
				cat ${UBOOT_NODTB_BINARY} ${UBOOT_DTB_SIGNED} > ${UBOOT_BINARY}
			fi
		fi
	fi
}

deploy_dtb() {
	type="$1"

	if [ -n "${type}" ]; then
		uboot_dtb_binary="u-boot-${type}-${PV}-${PR}.dtb"
		uboot_nodtb_binary="u-boot-nodtb-${type}-${PV}-${PR}.bin"
	else
		uboot_dtb_binary="${UBOOT_DTB_IMAGE}"
		uboot_nodtb_binary="${UBOOT_NODTB_IMAGE}"
	fi

	if [ -e "${UBOOT_DTB_SIGNED}" ]; then
		install -Dm644 ${UBOOT_DTB_SIGNED} ${DEPLOYDIR}/${uboot_dtb_binary}
		if [ -n "${type}" ]; then
			ln -sf ${uboot_dtb_binary} ${DEPLOYDIR}/${UBOOT_DTB_IMAGE}
		fi
	fi

	if [ -f "${UBOOT_NODTB_BINARY}" ]; then
		install -Dm644 ${UBOOT_NODTB_BINARY} ${DEPLOYDIR}/${uboot_nodtb_binary}
		if [ -n "${type}" ]; then
			ln -sf ${uboot_nodtb_binary} ${DEPLOYDIR}/${UBOOT_NODTB_IMAGE}
		fi
	fi
}

concat_spl_dtb() {
	if [ -e "${SPL_DIR}/${SPL_NODTB_BINARY}" ] && [ -e "${SPL_DIR}/${SPL_DTB_BINARY}" ] ; then
		if [ -n "${SPL_WITH_DTB_BINARY}" ] ; then
			test -e "${SPL_DIR}/${SPL_WITH_DTB_BINARY}" || \
				bbfatal "${SPL_WITH_DTB_BINARY} not found in ${SPL_DIR}. Set SPL_WITH_DTB_BINARY to the SPL image U-Boot assembled, or to an empty string."

			# U-Boot pads behind BSS before appending the device tree
			# ($(SPL_BIN)-pad.bin in scripts/Makefile.xpl); keep that offset.
			nodtb_size=$(stat -Lc %s ${SPL_DIR}/${SPL_NODTB_BINARY})
			image_size=$(stat -Lc %s ${SPL_DIR}/${SPL_WITH_DTB_BINARY})
			dtb_size=$(stat -Lc %s ${SPL_DIR}/${SPL_DTB_BINARY})
			dtb_offset=$(expr ${image_size} - ${dtb_size})
			if [ ${dtb_offset} -lt ${nodtb_size} ] ; then
				bbfatal "${SPL_WITH_DTB_BINARY} is smaller than ${SPL_NODTB_BINARY} and ${SPL_DTB_BINARY} combined."
			fi

			cp ${SPL_DIR}/${SPL_NODTB_BINARY} "${SPL_BINARY}"
			truncate -s ${dtb_offset} "${SPL_BINARY}"
			cat ${SPL_DIR}/${SPL_DTB_SIGNED} >> "${SPL_BINARY}"
		else
			cat ${SPL_DIR}/${SPL_NODTB_BINARY} ${SPL_DIR}/${SPL_DTB_SIGNED} > "${SPL_BINARY}"
		fi
	else
		bbwarn "Failure while adding public key to spl binary. Verified U-Boot boot won't be available."
	fi
}

deploy_spl_dtb() {
	type="$1"

	if [ -n "${type}" ]; then
		spl_dtb_binary="u-boot-spl-${type}-${PV}-${PR}.dtb"
		spl_nodtb_binary="u-boot-spl-nodtb-${type}-${PV}-${PR}.bin"
	else
		spl_dtb_binary="${SPL_DTB_IMAGE}"
		spl_nodtb_binary="${SPL_NODTB_IMAGE}"
	fi

	if [ -e "${SPL_DIR}/${SPL_DTB_SIGNED}" ] ; then
		install -Dm644 ${SPL_DIR}/${SPL_DTB_SIGNED} ${DEPLOYDIR}/${spl_dtb_binary}
		if [ -n "${type}" ]; then
			ln -sf ${spl_dtb_binary} ${DEPLOYDIR}/${SPL_DTB_IMAGE}
		fi
	fi

	if [ -f "${SPL_DIR}/${SPL_NODTB_BINARY}" ] ; then
		install -Dm644 ${SPL_DIR}/${SPL_NODTB_BINARY} ${DEPLOYDIR}/${spl_nodtb_binary}
		if [ -n "${type}" ]; then
			ln -sf ${spl_nodtb_binary} ${DEPLOYDIR}/${SPL_NODTB_IMAGE}
		fi
	fi

	# For backwards compatibility...
	install -Dm644 ${SPL_BINARY} ${DEPLOYDIR}/${SPL_IMAGE}
}

do_uboot_generate_rsa_keys() {
	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "False" ] && [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FIT_GENERATE_KEYS'), False)}" = "True" ]; then
		bbwarn "UBOOT_FIT_GENERATE_KEYS is set to True eventhough SPL_SIGN_ENABLE is set to False. The keys will not be generated as they won't be used."
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "True" ] && [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FIT_GENERATE_KEYS'), False)}" = "True" ]; then

		# Generate keys only if they don't already exist
		if [ ! -f "${SPL_SIGN_KEYDIR}/${SPL_SIGN_KEYNAME}".key ] || \
			[ ! -f "${SPL_SIGN_KEYDIR}/${SPL_SIGN_KEYNAME}".crt ]; then

			# make directory if it does not already exist
			mkdir -p "${SPL_SIGN_KEYDIR}"

			echo "Generating RSA private key for signing U-Boot fitImage"
			openssl genrsa ${UBOOT_FIT_KEY_GENRSA_ARGS} -out \
				"${SPL_SIGN_KEYDIR}/${SPL_SIGN_KEYNAME}".key \
				"${UBOOT_FIT_SIGN_NUMBITS}"

			echo "Generating certificate for signing U-Boot fitImage"
			openssl req ${UBOOT_FIT_KEY_REQ_ARGS} "${UBOOT_FIT_KEY_SIGN_PKCS}" \
				-key "${SPL_SIGN_KEYDIR}/${SPL_SIGN_KEYNAME}".key \
				-out "${SPL_SIGN_KEYDIR}/${SPL_SIGN_KEYNAME}".crt
		fi
	fi

}

addtask uboot_generate_rsa_keys before do_uboot_assemble_fitimage after do_compile

# Write the hash and signature nodes of the image node being written, as
# SPL_SIGN_CONF and SPL_SIGN_INDIVIDUAL ask for them
uboot_fitimage_image_signing() {
	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "True" ] && [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_CONF'), False)}" = "True" ] ; then
		cat << EOF >> ${UBOOT_ITS}
            hash-1 {
                algo = "${UBOOT_FIT_HASH_ALG}";
            };
EOF
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "True" ] && [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_INDIVIDUAL'), False)}" = "True" ] ; then
		cat << EOF >> ${UBOOT_ITS}
            signature {
                algo = "${UBOOT_FIT_HASH_ALG},${UBOOT_FIT_SIGN_ALG}";
                key-name-hint = "${SPL_SIGN_KEYNAME}";
            };
EOF
	fi
}

# Create a ITS file for the atf
uboot_fitimage_atf() {
	cat << EOF >> ${UBOOT_ITS}
        atf {
            description = "ARM Trusted Firmware";
            data = /incbin/("${UBOOT_FIT_ARM_TRUSTED_FIRMWARE_IMAGE}");
            type = "firmware";
            arch = "${UBOOT_ARCH}";
            os = "arm-trusted-firmware";
            load = <${UBOOT_FIT_ARM_TRUSTED_FIRMWARE_LOADADDRESS}>;
            entry = <${UBOOT_FIT_ARM_TRUSTED_FIRMWARE_ENTRYPOINT}>;
            compression = "none";
EOF
	uboot_fitimage_image_signing

	cat << EOF >> ${UBOOT_ITS}
        };
EOF
}

# Create a ITS file for the tee
uboot_fitimage_tee() {
	cat << EOF >> ${UBOOT_ITS}
        tee {
            description = "Trusted Execution Environment";
            data = /incbin/("${UBOOT_FIT_TEE_IMAGE}");
            type = "tee";
            arch = "${UBOOT_ARCH}";
            os = "tee";
            load = <${UBOOT_FIT_TEE_LOADADDRESS}>;
            entry = <${UBOOT_FIT_TEE_ENTRYPOINT}>;
            compression = "none";
EOF
	uboot_fitimage_image_signing

	cat << EOF >> ${UBOOT_ITS}
        };
EOF
}

# Create a ITS image node for an image from UBOOT_FIT_LOADABLES, given its
# name, file, load address, entry point, type, arch, os, compression and
# description
uboot_fitimage_loadable() {
	if [ -z "$2" ] || [ -z "$3" ] ; then
		bbfatal "UBOOT_FIT_LOADABLES: $1 needs UBOOT_FIT_LOADABLE_FILENAME[$1] and UBOOT_FIT_LOADABLE_LOADADDRESS[$1]"
	fi

	cat << EOF >> ${UBOOT_ITS}
        $1 {
            description = "$9";
            data = /incbin/("$2");
            type = "$5";
            arch = "$6";
EOF
	if [ -n "$7" ] ; then
		echo "            os = \"$7\";" >> ${UBOOT_ITS}
	fi
	echo "            load = <$3>;" >> ${UBOOT_ITS}
	if [ -n "$4" ] ; then
		echo "            entry = <$4>;" >> ${UBOOT_ITS}
	fi
	echo "            compression = \"$8\";" >> ${UBOOT_ITS}

	uboot_fitimage_image_signing

	cat << EOF >> ${UBOOT_ITS}
        };
EOF
}

# The uboot_fitimage_loadable calls for UBOOT_FIT_LOADABLES. The varflags are
# read as the task runs, so that a prefunc can still set them.
def uboot_fitimage_loadables(d):
    import shlex
    cmds = []
    for name in (d.getVar('UBOOT_FIT_LOADABLES') or '').split():
        def flag(var, default=''):
            return d.getVarFlag(var, name) or default
        args = [name,
                flag('UBOOT_FIT_LOADABLE_FILENAME'),
                flag('UBOOT_FIT_LOADABLE_LOADADDRESS'),
                flag('UBOOT_FIT_LOADABLE_ENTRYPOINT'),
                flag('UBOOT_FIT_LOADABLE_TYPE', 'firmware'),
                flag('UBOOT_FIT_LOADABLE_ARCH', d.getVar('UBOOT_ARCH')),
                flag('UBOOT_FIT_LOADABLE_OS'),
                flag('UBOOT_FIT_LOADABLE_COMPRESSION', 'none'),
                flag('UBOOT_FIT_LOADABLE_DESCRIPTION', '%s loadable' % name)]
        cmds.append('uboot_fitimage_loadable ' + ' '.join(shlex.quote(a) for a in args))
    return '\n'.join(cmds)

# Create a ITS configuration node, given its name, description, firmware,
# loadables and fdt image, signed as SPL_SIGN_CONF asks for it
uboot_fitimage_configuration() {
	conf_firmware=""
	conf_fdt=""
	conf_sign_images="\"loadables\""

	if [ -n "$3" ] ; then
		conf_firmware="firmware = \"$3\";"
		conf_sign_images="\"firmware\", ${conf_sign_images}"
	fi

	if [ -n "$5" ] ; then
		conf_fdt="fdt = \"$5\";"
		conf_sign_images="${conf_sign_images}, \"fdt\""
	fi

	cat << EOF >> ${UBOOT_ITS}
        $1 {
            description = "$2";
            ${conf_firmware}
            loadables = $4;
            ${conf_fdt}
EOF

	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "True" ] && [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_CONF'), False)}" = "True" ] ; then
		cat << EOF >> ${UBOOT_ITS}
            signature {
                algo = "${UBOOT_FIT_HASH_ALG},${UBOOT_FIT_SIGN_ALG}";
                key-name-hint = "${SPL_SIGN_KEYNAME}";
                sign-images = ${conf_sign_images};
            };
EOF
	fi

	cat << EOF >> ${UBOOT_ITS}
        };
EOF
}

# Create a ITS configuration node for a configuration from
# UBOOT_FIT_CONFIGURATIONS, given its name, description, firmware and
# loadables
uboot_fitimage_user_configuration() {
	images="uboot fdt ${UBOOT_FIT_LOADABLES}"
	if [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FIT_TEE'), False)}" = "True" ] ; then
		images="$images tee"
	fi
	if [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FIT_ARM_TRUSTED_FIRMWARE'), False)}" = "True" ] ; then
		images="$images atf"
	fi

	if [ -z "$4" ] ; then
		bbfatal "UBOOT_FIT_CONFIGURATIONS: $1 needs UBOOT_FIT_CONFIGURATION_LOADABLES[$1]"
	fi

	loadables=""
	for image in $3 $4 ; do
		case " $images " in
		*" $image "*)
			;;
		*)
			bbfatal "UBOOT_FIT_CONFIGURATIONS: $1 has no $image image to load"
			;;
		esac
	done
	for image in $4 ; do
		loadables="${loadables}${loadables:+, }\"$image\""
	done

	uboot_fitimage_configuration "$1" "$2" "$3" "$loadables" ""
}

# The uboot_fitimage_user_configuration calls for UBOOT_FIT_CONFIGURATIONS
def uboot_fitimage_user_configurations(d):
    import shlex
    cmds = []
    for name in (d.getVar('UBOOT_FIT_CONFIGURATIONS') or '').split():
        args = [name,
                d.getVarFlag('UBOOT_FIT_CONFIGURATION_DESCRIPTION', name) or name,
                d.getVarFlag('UBOOT_FIT_CONFIGURATION_FIRMWARE', name) or '',
                ' '.join((d.getVarFlag('UBOOT_FIT_CONFIGURATION_LOADABLES', name) or '').split())]
        cmds.append('uboot_fitimage_user_configuration ' + ' '.join(shlex.quote(a) for a in args))
    return '\n'.join(cmds)

# The calls to uboot_fitimage_loadable and
# uboot_fitimage_user_configuration only appear once the lists are
# expanded, and the varflags are read through a name
uboot_fitimage_assemble[vardeps] += "uboot_fitimage_loadable \
    uboot_fitimage_user_configuration \
    UBOOT_FIT_LOADABLE_FILENAME UBOOT_FIT_LOADABLE_LOADADDRESS \
    UBOOT_FIT_LOADABLE_ENTRYPOINT UBOOT_FIT_LOADABLE_TYPE \
    UBOOT_FIT_LOADABLE_ARCH UBOOT_FIT_LOADABLE_OS \
    UBOOT_FIT_LOADABLE_COMPRESSION UBOOT_FIT_LOADABLE_DESCRIPTION \
    UBOOT_FIT_CONFIGURATION_LOADABLES UBOOT_FIT_CONFIGURATION_FIRMWARE \
    UBOOT_FIT_CONFIGURATION_DESCRIPTION"

# Create a ITS file for the U-boot FIT, for use when
# we want to sign it so that the SPL can verify it
uboot_fitimage_assemble() {
	conf_loadables="\"uboot\""
	rm -f ${UBOOT_ITS} ${UBOOT_FITIMAGE_BINARY}

	# First we create the ITS script
	cat << EOF >> ${UBOOT_ITS}
/dts-v1/;

/ {
    description = "${UBOOT_FIT_DESC}";
    #address-cells = <${UBOOT_FIT_ADDRESS_CELLS}>;

    images {
        uboot {
            description = "U-Boot image";
            data = /incbin/("${UBOOT_NODTB_BINARY}");
            type = "standalone";
            os = "u-boot";
            arch = "${UBOOT_ARCH}";
            compression = "none";
            load = <${UBOOT_FIT_UBOOT_LOADADDRESS}>;
            entry = <${UBOOT_FIT_UBOOT_ENTRYPOINT}>;
EOF

	uboot_fitimage_image_signing

	cat << EOF >> ${UBOOT_ITS}
        };
        fdt {
            description = "U-Boot FDT";
            data = /incbin/("${UBOOT_DTB_BINARY}");
            type = "flat_dt";
            arch = "${UBOOT_ARCH}";
            compression = "none";
EOF

	uboot_fitimage_image_signing

	cat << EOF >> ${UBOOT_ITS}
        };
EOF
	if [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FIT_TEE'), False)}" = "True" ] ; then
		# Listed behind U-Boot: an SPL handing off to the ARM Trusted
		# Firmware only describes the images it loaded to the next stage
		# once it has loaded the one it appends the device tree to.
		conf_loadables="${conf_loadables}, \"tee\""
		uboot_fitimage_tee
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FIT_ARM_TRUSTED_FIRMWARE'), False)}" = "True" ] ; then
		conf_loadables="\"atf\", ${conf_loadables}"
		uboot_fitimage_atf
	fi

	if [ -n "${UBOOT_FIT_USER_SETTINGS}" ] ; then
		printf "%b" "${UBOOT_FIT_USER_SETTINGS}" >> ${UBOOT_ITS}
	fi

	${@uboot_fitimage_loadables(d)}

	if [ -n "${UBOOT_FIT_CONF_USER_LOADABLES}" ] ; then
		conf_loadables="${conf_loadables}${UBOOT_FIT_CONF_USER_LOADABLES}"
	fi

	for image in ${UBOOT_FIT_CONF_LOADABLES} ; do
		case " ${UBOOT_FIT_LOADABLES} " in
		*" $image "*)
			conf_loadables="${conf_loadables}, \"$image\""
			;;
		*)
			bbfatal "UBOOT_FIT_CONF_LOADABLES: $image is not in UBOOT_FIT_LOADABLES"
			;;
		esac
	done

	cat << EOF >> ${UBOOT_ITS}
    };

    configurations {
        default = "conf";
EOF

	uboot_fitimage_configuration "conf" "${UBOOT_FIT_CONF_DESC}" \
		"${UBOOT_FIT_CONF_FIRMWARE}" "${conf_loadables}" "fdt"

	${@uboot_fitimage_user_configurations(d)}

	cat << EOF >> ${UBOOT_ITS}
    };
};
EOF

	#
	# Assemble the U-boot FIT image
	#
	${UBOOT_MKIMAGE} \
		${@'-D "${SPL_MKIMAGE_DTCOPTS}"' if len('${SPL_MKIMAGE_DTCOPTS}') else ''} \
		${UBOOT_FIT_MKIMAGE_EXTRA_OPTS} \
		-f ${UBOOT_ITS} \
		${UBOOT_FITIMAGE_BINARY}

	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "True" ] ; then
		if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_CONF'), False)}" != "True" ] && [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_INDIVIDUAL'), False)}" != "True" ] ; then
			bbfatal "SPL_SIGN_ENABLE = True requires SPL_SIGN_CONF = True or SPL_SIGN_INDIVIDUAL = True"
		fi

		if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_CONF'), False)}" != "True" ] ; then
			bbwarn "SPL_SIGN_CONF is disabled. FIT configuration signing is recommended for SPL verified boot."
		fi

		if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_INDIVIDUAL'), False)}" = "True" ] ; then
			bbwarn "SPL_SIGN_INDIVIDUAL = True is enabled for compatibility only. It is INSECURE. Individual image signatures do not replace configuration signing."
		fi

		if [ -n "${SPL_DTB_BINARY}" ] ; then
			#
			# Sign the U-boot FIT image and add public key to SPL dtb.
			# Work on a copy of the DTB so that the compile output is
			# never modified in-place.  Without this, sequential test
			# runs that reuse the same work directory accumulate public
			# key nodes from previous runs, causing mkimage to require
			# all of them when verifying the conf signature.
			#
			cp ${SPL_DIR}/${SPL_DTB_BINARY} ${SPL_DIR}/${SPL_DTB_SIGNED}
			${UBOOT_MKIMAGE_SIGN} \
				${@'-D "${SPL_MKIMAGE_DTCOPTS}"' if len('${SPL_MKIMAGE_DTCOPTS}') else ''} \
				${UBOOT_FIT_MKIMAGE_EXTRA_OPTS} \
				-F -k "${SPL_SIGN_KEYDIR}" \
				-K "${SPL_DIR}/${SPL_DTB_SIGNED}" \
				-r ${UBOOT_FITIMAGE_BINARY} \
				${SPL_MKIMAGE_SIGN_ARGS}

			# Verify the U-boot FIT image and SPL dtb
			${UBOOT_FIT_CHECK_SIGN} \
				-k "${SPL_DIR}/${SPL_DTB_SIGNED}" \
				-f ${UBOOT_FITIMAGE_BINARY}

			# fit_check_sign only checks the default configuration
			# unless told otherwise, so check the others too
			for conf in ${UBOOT_FIT_CONFIGURATIONS} ; do
				${UBOOT_FIT_CHECK_SIGN} \
					-k "${SPL_DIR}/${SPL_DTB_SIGNED}" \
					-f ${UBOOT_FITIMAGE_BINARY} \
					-c "$conf"
			done
		else
			# Sign the U-boot FIT image
			${UBOOT_MKIMAGE_SIGN} \
				${@'-D "${SPL_MKIMAGE_DTCOPTS}"' if len('${SPL_MKIMAGE_DTCOPTS}') else ''} \
				${UBOOT_FIT_MKIMAGE_EXTRA_OPTS} \
				-F -k "${SPL_SIGN_KEYDIR}" \
				-r ${UBOOT_FITIMAGE_BINARY} \
				${SPL_MKIMAGE_SIGN_ARGS}
		fi
	fi
}

uboot_assemble_fitimage_helper() {
	type="$1"
	binary="$2"

	if [ "${@d.getBool('UBOOT_SIGN_ENABLE')}" = "True" ] && [ -n "${UBOOT_DTB_BINARY}" ] ; then
		concat_dtb "$type" "$binary"
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FITIMAGE_ENABLE'), False)}" = "True" ]; then
		uboot_fitimage_assemble
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "True" ] && [ -n "${SPL_DTB_BINARY}" ] ; then
		concat_spl_dtb
	fi
}

do_uboot_assemble_fitimage() {
	if [ -n "${UBOOT_CONFIG}" ]; then
		unset i
		for config in ${UBOOT_MACHINE}; do
			unset j k
			i=$(expr $i + 1);
			for type in ${UBOOT_CONFIG}; do
				j=$(expr $j + 1);
				if [ $j -eq $i ]; then
					break;
				fi
			done

			builddir="${config}-${type}"

			config_binary=$(uboot_config_get_indexed_value "${UBOOT_CONFIG_BINARY}" $i)

			cd ${B}/${builddir}
			uboot_assemble_fitimage_helper ${type} ${config_binary}
		done
	else
		cd ${B}
		uboot_assemble_fitimage_helper "" ${UBOOT_BINARY}
	fi
}

addtask uboot_assemble_fitimage before do_install do_deploy after do_compile

deploy_helper() {
	type="$1"

	if [ "${@d.getBool('UBOOT_SIGN_ENABLE')}" = "True" ] && [ -n "${UBOOT_DTB_SIGNED}" ] ; then
		deploy_dtb $type
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FITIMAGE_ENABLE'), False)}" = "True" ]; then
		if [ -n "${type}" ]; then
			uboot_its_image="u-boot-its-${type}-${PV}-${PR}"
			uboot_fitimage_image="u-boot-fitImage-${type}-${PV}-${PR}"
		else
			uboot_its_image="${UBOOT_ITS_IMAGE}"
			uboot_fitimage_image="${UBOOT_FITIMAGE_IMAGE}"
		fi

		install -Dm644 ${UBOOT_FITIMAGE_BINARY} ${DEPLOYDIR}/$uboot_fitimage_image
		install -Dm644 ${UBOOT_ITS} ${DEPLOYDIR}/$uboot_its_image

		if [ -n "${type}" ]; then
			ln -sf $uboot_its_image ${DEPLOYDIR}/${UBOOT_ITS_IMAGE}
			ln -sf $uboot_fitimage_image ${DEPLOYDIR}/${UBOOT_FITIMAGE_IMAGE}
		fi
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "True" ] && [ -n "${SPL_DTB_BINARY}" ] ; then
		deploy_spl_dtb $type
	fi
}

do_deploy:prepend() {
	if [ -n "${UBOOT_CONFIG}" ]; then
		unset i j k
		for config in ${UBOOT_MACHINE}; do
			i=$(expr $i + 1);
			for type in ${UBOOT_CONFIG}; do
				j=$(expr $j + 1);
				if [ $j -eq $i ]; then
					builddir="${config}-${type}"
					cd ${B}/${builddir}
					deploy_helper ${type}
				fi
			done
			unset j
		done
		unset i
	else
		cd ${B}
		deploy_helper ""
	fi

	if [ "${@d.getBool('UBOOT_SIGN_ENABLE')}" = "True" ] && [ -n "${UBOOT_DTB_BINARY}" ] ; then
		ln -sf ${UBOOT_DTB_IMAGE} ${DEPLOYDIR}/${UBOOT_DTB_BINARY}
		ln -sf ${UBOOT_DTB_IMAGE} ${DEPLOYDIR}/${UBOOT_DTB_SYMLINK}
		ln -sf ${UBOOT_NODTB_IMAGE} ${DEPLOYDIR}/${UBOOT_NODTB_SYMLINK}
		ln -sf ${UBOOT_NODTB_IMAGE} ${DEPLOYDIR}/${UBOOT_NODTB_BINARY}
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FITIMAGE_ENABLE'), False)}" = "True" ] ; then
		ln -sf ${UBOOT_ITS_IMAGE} ${DEPLOYDIR}/${UBOOT_ITS}
		ln -sf ${UBOOT_ITS_IMAGE} ${DEPLOYDIR}/${UBOOT_ITS_SYMLINK}
		ln -sf ${UBOOT_FITIMAGE_IMAGE} ${DEPLOYDIR}/${UBOOT_FITIMAGE_BINARY}
		ln -sf ${UBOOT_FITIMAGE_IMAGE} ${DEPLOYDIR}/${UBOOT_FITIMAGE_SYMLINK}
	fi

	if [ "${@bb.utils.to_boolean(d.getVar('SPL_SIGN_ENABLE'), False)}" = "True" ] && [ -n "${SPL_DTB_BINARY}" ] ; then
		ln -sf ${SPL_DTB_IMAGE} ${DEPLOYDIR}/${SPL_DTB_SYMLINK}
		ln -sf ${SPL_DTB_IMAGE} ${DEPLOYDIR}/${SPL_DTB_BINARY}
		ln -sf ${SPL_NODTB_IMAGE} ${DEPLOYDIR}/${SPL_NODTB_SYMLINK}
		ln -sf ${SPL_NODTB_IMAGE} ${DEPLOYDIR}/${SPL_NODTB_BINARY}
	fi
}

do_deploy:append() {
	# If we're creating a u-boot fitImage, point u-boot.bin
	# symlink since it might get used by image recipes
	if [ "${@bb.utils.to_boolean(d.getVar('UBOOT_FITIMAGE_ENABLE'), False)}" = "True" ] ; then
		ln -sf ${UBOOT_FITIMAGE_IMAGE} ${DEPLOYDIR}/${UBOOT_BINARY}
		ln -sf ${UBOOT_FITIMAGE_IMAGE} ${DEPLOYDIR}/${UBOOT_SYMLINK}
	fi
}
