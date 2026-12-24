#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

import os
import re
import shlex
import logging
import pprint

import bb.utils
import oe.fitimage

from bb import BBHandledException
from oeqa.selftest.case import OESelftestTestCase
from oeqa.utils.commands import runCmd, bitbake, get_bb_vars, get_bb_vars_flags, get_bb_var


class BbVarsMockGenKeys:
    def __init__(self, keydir, gen_keys="0", sign_enabled="0", keyname="", sign_ind="0", img_keyname=""):
        self.bb_vars = {
            'FIT_GENERATE_KEYS': gen_keys,
            'FIT_KEY_GENRSA_ARGS': "-F4",
            'FIT_KEY_REQ_ARGS': "-batch -new",
            'FIT_KEY_SIGN_PKCS': "-x509",
            'FIT_SIGN_INDIVIDUAL': sign_ind,
            'FIT_SIGN_NUMBITS': "3072",
            'UBOOT_SIGN_ENABLE': sign_enabled,
            'UBOOT_SIGN_IMG_KEYNAME': img_keyname,
            'UBOOT_SIGN_KEYDIR': keydir,
            'UBOOT_SIGN_KEYNAME': keyname,
        }

    def getVar(self, var):
        return self.bb_vars[var]

class FitImageTestCase(OESelftestTestCase):
    """Test functions usable for testing kernel-fit-image.bbclass and uboot-sign.bbclass

    A brief summary showing the structure of a test case:

    self._test_fitimage()
        # Generate a local.conf file and bitbake the bootloader or the kernel
        self._bitbake_fit_image()

        # Check if the its file contains the expected paths and attributes.
        # The _get_req_* functions are implemented by more specific chield classes.
        self._check_its_file()
            req_its_paths, not_req_its_paths = self._get_req_its_paths()
            req_sigvalues_config = self._get_req_sigvalues_config()
            req_sigvalues_image = self._get_req_sigvalues_image()
            # Compare the its file against req_its_paths, not_req_its_paths,
            #                              req_sigvalues_config, req_sigvalues_image

        # Call the dumpimage utiliy and check that it prints all the expected paths and attributes
        # The _get_req_* functions are implemented by more specific chield classes.
        self._check_fitimage()
            self._get_req_sections()
            # Compare the output of the dumpimage utility against
    """

    MKIMAGE_HASH_LENGTHS = { 'sha256': 64, 'sha384': 96, 'sha512': 128 }
    MKIMAGE_SIGNATURE_LENGTHS = { 'rsa2048': 512, 'rsa3072' : 768 }

    # Machine-specific bitbake variable settings for OE-core machines.
    # Each entry maps a MACHINE name to the bitbake config lines that tests need
    # in order to build a kernel FIT image and/or a U-Boot FIT image on that
    # machine. Tests call _config_add_machine_settings() which reads the
    # current MACHINE and appends the matching block.
    #
    # Keys used by the kernel / KernelFitImageBase tests:
    #   KERNEL_DEVICETREE     - at least one DTB that the kernel ships
    #   FIT_CONF_DEFAULT_DTB  - default FIT configuration DTB (basename only)
    #
    # Keys used by the UBoot / UBootFitImageTests tests:
    #   UBOOT_MACHINE    - defconfig that produces an MLO/SPL + U-Boot
    #   UBOOT_DTB_BINARY - the DTB file embedded in the U-Boot FIT image
    #   UBOOT_ARCH       - architecture string used by mkimage
    #
    # Capability sub-dicts (keys starting with '_cap_') declare optional board
    # features. Their presence signals the capability; their contents (if any)
    # are extra bitbake variables that tests should emit via
    # _config_add_machine_capability(). Tests that require a capability call
    # _get_machine_capability() and skip when it returns None.
    #
    # Defined capabilities:
    #   _cap_spl_dtb  - board produces spl/u-boot-spl.dtb (CONFIG_SPL_OF_CONTROL=y)
    #   _cap_atf_tee  - board supports ATF + TEE in the U-Boot FIT image
    #
    # A capability sub-dict may override UBOOT_MACHINE (and SPL_BINARY etc.) so
    # that one MACHINE can use different defconfigs depending on what the test
    # needs. Because _config_add_machine_capability() emits after
    # _config_add_machine_settings(), the capability's UBOOT_MACHINE wins.
    # Example: a future _cap_spl_dtb for qemuarm64 could specify an arm64
    # defconfig with CONFIG_SPL_OF_CONTROL=y.
    #
    # Some boards (e.g. all Allwinner/sunxi arm64) require a BL31 binary at
    # compile time regardless of whether the U-Boot FIT image exposes an ATF
    # node. Use the top-level '_bl31_image' key for this build-time dependency
    # so that _bitbake_fit_image() can inject BL31 for any defconfig used on
    # that machine, not just when _cap_atf_tee is requested. Since the real
    # ATF and TEE recipes are not in oe-core, the test recipe generates dummy
    # files and _bitbake_fit_image(). This would not allow to boot real hardware
    # but is sufficient for testing the presence of the corresponding nodes in
    # the its file and the FIT image.
    _MACHINE_SETTINGS = {
        "qemuarm": {
            "KERNEL_DEVICETREE": "arm/versatile-pb.dtb arm/versatile-ab.dtb",
            "FIT_CONF_DEFAULT_DTB": "arm/versatile-pb.dtb",
            "UBOOT_MACHINE": "am57xx_evm_defconfig",
            "UBOOT_DTB_BINARY": "u-boot.dtb",
            "UBOOT_ARCH": "arm",
            "SPL_BINARY": "MLO",
            # am57xx_evm produces spl/u-boot-spl.dtb (CONFIG_SPL_OF_CONTROL=y)
            "_cap_spl_dtb": {},
        },
        "qemuarm64": {
            "KERNEL_DEVICETREE": "arm/foundation-v8.dtb",
            "FIT_CONF_DEFAULT_DTB": "arm/foundation-v8.dtb",
            "UBOOT_MACHINE": "pine64_plus_defconfig",
            "UBOOT_DTB_BINARY": "u-boot.dtb",
            "UBOOT_ARCH": "arm64",
            "SPL_BINARY": "spl/sunxi-spl.bin",
            # BL31 is required at build time by binman for ALL arm64 builds on this machine,
            # regardless of which defconfig or capability is selected.
            "_bl31_image": "${TOPDIR}/atf-dummy.bin",
            # Capability: produces spl/u-boot-spl.dtb (CONFIG_SPL_OF_CONTROL=y).
            # evb-rk3399_defconfig is arm64 + CONFIG_SPL_OF_CONTROL=y, so it produces
            # spl/u-boot-spl.dtb which is needed for SPL FIT image signing tests.
            # Overrides UBOOT_MACHINE and SPL_BINARY from the base settings.
            "_cap_spl_dtb": {
                "UBOOT_MACHINE": "evb-rk3399_defconfig",
                "SPL_BINARY": "spl/u-boot-spl.bin",
            },
            # Capability: ATF + TEE nodes in the U-Boot FIT image
            "_cap_atf_tee": {
                "UBOOT_FIT_TEE": "True",
                "UBOOT_FIT_TEE_IMAGE": "${TOPDIR}/tee-dummy.bin",
                "UBOOT_FIT_TEE_LOADADDRESS": "0x80180000",
                "UBOOT_FIT_TEE_ENTRYPOINT": "0x80180000",
                "UBOOT_FIT_ARM_TRUSTED_FIRMWARE": "True",
                "UBOOT_FIT_ARM_TRUSTED_FIRMWARE_IMAGE": "${TOPDIR}/atf-dummy.bin",
                "UBOOT_FIT_ARM_TRUSTED_FIRMWARE_LOADADDRESS": "0x80280000",
                "UBOOT_FIT_ARM_TRUSTED_FIRMWARE_ENTRYPOINT": "0x80280000",
            },
        },
        # x86-64 uses setup.bin instead of DTBs; KERNEL_DEVICETREE is intentionally absent.
        # KERNEL_SETUP_BIN declares that the kernel build is expected to produce setup.bin.
        "qemux86-64": {
            "UBOOT_MACHINE": "qemu-x86_64_defconfig",
            "UBOOT_ARCH": "x86",
            "KERNEL_SETUP_BIN": "setup.bin",
        },
    }

    @staticmethod
    def _get_machine_settings(machine):
        """Return machine-specific bitbake settings for the given MACHINE.

        Raises KeyError when the machine is not listed in _MACHINE_SETTINGS.
        Callers that run bitbake should call _get_machine_or_skip() first so
        the test is skipped rather than errored for unknown machines.
        """
        return FitImageTestCase._MACHINE_SETTINGS[machine]

    @staticmethod
    def _config_add_machine_settings(config, machine, keys=None):
        """Append machine-specific variable assignments to a config string.

        Args:
            config: The bitbake config string to extend.
            machine: The MACHINE value (from get_bb_var("MACHINE")).
            keys: Optional list of keys to include (e.g. ["KERNEL_DEVICETREE",
                  "FIT_CONF_DEFAULT_DTB"]).  When None all non-empty settings
                  for the machine are appended.

        Returns:
            The extended config string.
        """
        settings = FitImageTestCase._get_machine_settings(machine)
        for key, value in settings.items():
            if key.startswith('_'):
                continue
            if keys is not None and key not in keys:
                continue
            if value:
                config += '%s = "%s"\n' % (key, value)
        return config

    @staticmethod
    def _get_machine_capability(machine, cap_name):
        """Return the capability sub-dict for a machine, or None if absent.

        Capability sub-dicts are entries whose keys start with '_cap_' in
        _MACHINE_SETTINGS.  Their presence indicates a board feature; their
        contents (if non-empty) are extra bitbake variables to emit.

        Returns None when the machine does not declare the capability.
        Most callers should use _config_add_machine_capability() instead,
        which skips the test automatically when the capability is absent.
        """
        return FitImageTestCase._MACHINE_SETTINGS.get(machine, {}).get(cap_name)

    def _require_machine_capability(self, config, machine, cap_name):
        """Append capability-specific variable assignments to a config string.

        If the machine does not have the named capability sub-dict, the test is
        skipped automatically via self.skipTest().  Callers do not need a
        separate _get_machine_capability() guard before calling this method.

        Args:
            config:   The bitbake config string to extend.
            machine:  The MACHINE value (from get_bb_var("MACHINE")).
            cap_name: Capability name, e.g. '_cap_atf_tee' or '_cap_spl_dtb'.

        Returns:
            The extended config string.
        """
        cap = FitImageTestCase._MACHINE_SETTINGS.get(machine, {}).get(cap_name)
        if cap is None:
            self.skipTest(
                "MACHINE=%s does not provide capability %s" % (machine, cap_name)
            )
        for key, value in cap.items():
            if value:
                config += '%s = "%s"\n' % (key, value)
        return config

    def _get_machine_or_skip(self):
        """Read the current MACHINE and skip this test if it is not supported.

        Tests that need machine-specific settings (KERNEL_DEVICETREE, U-Boot
        defconfig, etc.) call this at the start instead of hard-coding
        MACHINE = "...".  The machine name is returned so it can be passed to
        _config_add_machine_settings().

        The test is skipped rather than failed when the machine is unknown so
        that the suite remains green on machines that simply haven't been
        enumerated in _MACHINE_SETTINGS yet.
        """
        machine = get_bb_var("MACHINE")
        if machine not in FitImageTestCase._MACHINE_SETTINGS:
            self.skipTest(
                "MACHINE=%s is not listed in FitImageTestCase._MACHINE_SETTINGS; "
                "add an entry to run these tests on that machine" % machine)
        return machine

    def _gen_signing_key(self, bb_vars):
        """Generate a key pair and a singing certificate

        Generate a UBOOT_SIGN_KEYNAME in the UBOOT_SIGN_KEYDIR similar to what
        the FIT_GENERATE_KEYS feature does. However, having a static key is
        probably a more realistic use case than generating a random key with
        each clean build. So this needs to be tested as well.
        The FIT_GENERATE_KEYS generates 2 keys: The UBOOT_SIGN_KEYNAME and the
        UBOOT_SIGN_IMG_KEYNAME. The UBOOT_SIGN_IMG_KEYNAME is used by the
        FIT_SIGN_INDIVIDUAL feature only. Testing if everything is working if
        there is only one key available is important as well. Therefore this
        function generates only the keys which are really needed, not just two.
        """

        # Define some variables which are usually defined by image-fitimage.conf
        fit_sign_numbits = bb_vars.get('FIT_SIGN_NUMBITS', "3072")
        fit_key_genrsa_args = bb_vars.get('FIT_KEY_GENRSA_ARGS', "-F4")
        fit_key_req_args =  bb_vars.get('FIT_KEY_REQ_ARGS', "-batch -new")
        fit_key_sign_pkcs = bb_vars.get('FIT_KEY_SIGN_PKCS', "-x509")

        uboot_sign_keydir = bb_vars['UBOOT_SIGN_KEYDIR']
        sign_keys = [bb_vars['UBOOT_SIGN_KEYNAME']]
        if bb.utils.to_boolean(bb_vars['FIT_SIGN_INDIVIDUAL']):
            sign_keys.append(bb_vars['UBOOT_SIGN_IMG_KEYNAME'])
        for sign_key in sign_keys:
            sing_key_path = os.path.join(uboot_sign_keydir, sign_key)
            if not os.path.isdir(uboot_sign_keydir):
                os.makedirs(uboot_sign_keydir)
            openssl_bindir = FitImageTestCase._setup_native('openssl-native')
            openssl_path = os.path.join(openssl_bindir, 'openssl')
            runCmd("%s genrsa %s -out %s.key %s" % (
                openssl_path,
                fit_key_genrsa_args,
                sing_key_path,
                fit_sign_numbits
            ))
            runCmd("%s req %s %s -key %s.key -out %s.crt" % (
                openssl_path,
                fit_key_req_args,
                fit_key_sign_pkcs,
                sing_key_path,
                sing_key_path
            ))

    @staticmethod
    def _gen_elf64_dummy(file_path, load_addr=0x80000000):
        """Generate a minimal valid ELF64 (ARM64, little-endian) file.

        Some boards (e.g. RK3399) let binman parse BL31 as an ELF to extract
        load/entry addresses.  A plain random binary fails ELF magic checks, so
        we need a structurally valid ELF even for a dummy/fake binary.
        """
        import struct
        payload = b'\x00' * 4
        phoff = 64                    # program header immediately after ELF header
        payload_off = phoff + 56      # after one ELF64 program header entry
        elf_ident = (
            b'\x7fELF'   # magic
            + b'\x02'    # ELFCLASS64
            + b'\x01'    # ELFDATA2LSB
            + b'\x01'    # EV_CURRENT
            + b'\x00' * 9  # OS/ABI + padding
        )
        elf_header = struct.pack(
            '<HHIQQQIHHHHHH',
            2,            # e_type  = ET_EXEC
            0xb7,         # e_machine = EM_AARCH64
            1,            # e_version = EV_CURRENT
            load_addr,    # e_entry
            phoff,        # e_phoff
            0,            # e_shoff
            0,            # e_flags
            64,           # e_ehsize
            56,           # e_phentsize
            1,            # e_phnum
            64,           # e_shentsize
            0,            # e_shnum
            0,            # e_shstrndx
        )
        ph = struct.pack(
            '<IIQQQQQQ',
            1,            # p_type  = PT_LOAD
            5,            # p_flags = PF_R | PF_X
            payload_off,  # p_offset
            load_addr,    # p_vaddr
            load_addr,    # p_paddr
            len(payload), # p_filesz
            len(payload), # p_memsz
            0x1000,       # p_align
        )
        with open(file_path, 'wb') as f:
            f.write(elf_ident + elf_header + ph + payload)

    def _gen_atf_tee_dummy_images(self, bb_vars):
        """Generate dummy ATF and TEE images when the corresponding variables are defined

        This is needed for testing the presence of the corresponding nodes in the its file and the FIT image.
        For arm64 this is more or less a hard dependency because the BL31 binary is needed for the build to succeed.
        """
        if bb.utils.to_boolean(bb_vars.get('UBOOT_FIT_ARM_TRUSTED_FIRMWARE'), False):
            dummy_atf = os.path.join(self.builddir, bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE_IMAGE'])
            FitImageTestCase._gen_elf64_dummy(dummy_atf)

        if bb.utils.to_boolean(bb_vars.get('UBOOT_FIT_TEE'), False):
            dummy_tee = os.path.join(self.builddir, bb_vars['UBOOT_FIT_TEE_IMAGE'])
            FitImageTestCase._gen_elf64_dummy(dummy_tee)

    @staticmethod
    def _setup_native(native_recipe):
        """Build a native recipe and return the path to its bindir in RECIPE_SYSROOT_NATIVE"""
        bitbake(native_recipe + " -c addto_recipe_sysroot")
        vars = get_bb_vars(['RECIPE_SYSROOT_NATIVE', 'bindir'], native_recipe)
        return os.path.join(vars['RECIPE_SYSROOT_NATIVE'], vars['bindir'])

    def _verify_fit_image_signature(self, uboot_tools_bindir, fitimage_path, dtb_path, conf_name=None):
        """Verify the signature of a fit configuration

        The fit_check_sign utility from u-boot-tools-native is called.
        uboot-fit_check_sign -f fitImage -k $dtb_path -c conf-$dtb_name
        dtb_path refers to a binary device tree containing the public key.
        """
        fit_check_sign_path = os.path.join(uboot_tools_bindir, 'uboot-fit_check_sign')
        cmd = '%s -f %s -k %s' % (fit_check_sign_path, fitimage_path, dtb_path)
        if conf_name:
            cmd += ' -c %s' % conf_name
        result = runCmd(cmd)
        self.logger.debug("%s\nreturned: %s\n%s", cmd, str(result.status), result.output)
        self.assertIn("Signature check OK", result.output)

    def _verify_dtb_property(self, dtc_bindir, dtb_path, node_path, property_name, req_property, absent=False):
        """Verify device tree properties

        The fdtget utility from dtc-native is called and the property is compared.
        """
        fdtget_path = os.path.join(dtc_bindir, 'fdtget')
        cmd = '%s %s %s %s' % (fdtget_path, dtb_path, node_path, property_name)
        if absent:
            result = runCmd(cmd, ignore_status=True)
            self.logger.debug("%s\nreturned: %s\n%s", cmd, str(result.status), result.output)
            self.assertIn("FDT_ERR_NOTFOUND", result.output)
        else:
            result = runCmd(cmd)
            self.logger.debug("%s\nreturned: %s\n%s", cmd, str(result.status), result.output)
            self.assertEqual(req_property, result.output.strip())

    @staticmethod
    def _find_string_in_bin_file(file_path, search_string):
        """find strings in a binary file

        Shell equivalent: strings "$1" | grep "$2" | wc -l
        return number of matches
        """
        found_positions = 0
        with open(file_path, 'rb') as file:
            content = file.read().decode('ascii', errors='ignore')
            found_positions = content.count(search_string)
        return found_positions

    @staticmethod
    def _get_uboot_mkimage_sign_args(uboot_mkimage_sign_args):
        """Retrive the string passed via -c to the mkimage command

        Example: If a build configutation defines
          UBOOT_MKIMAGE_SIGN_ARGS = "-c 'a smart comment'"
        this function returns "a smart comment"
        """
        a_comment = None
        if uboot_mkimage_sign_args:
            mkimage_args = shlex.split(uboot_mkimage_sign_args)
            try:
                c_index = mkimage_args.index('-c')
                a_comment = mkimage_args[c_index+1]
            except ValueError:
                pass
        return a_comment

    @staticmethod
    def _apply_dtbvendored(bb_vars,dtb):
        """ This is (and should remain) the same logic that is in kernel-fit-image.bbclass
        """
        if not bb.utils.to_boolean(bb_vars.get('KERNEL_DTBVENDORED')):
            mapped_name = os.path.basename(dtb)
        else:
            mapped_name = dtb.replace('/', '_')
        return mapped_name

    # Variables of the test-dtbs-as-ext recipe describing the DTBs it provides
    EXT_DTB_RECIPE = "test-dtbs-as-ext"
    EXT_DTB_VARS = ('DT_FILES', 'TEST_DTB_SYMLINKS', 'TEST_EXTRA_DTB')

    @staticmethod
    def _get_external_dtb_files(bb_vars):
        """Return the DTBs and DTB symlinks {symlink: target} provided by test-dtbs-as-ext

        The names are taken from the variables of the recipe. They are sorted like
        kernel-fit-image.bbclass sorts the files of EXTERNAL_KERNEL_DEVICETREE.
        """
        dtbs = (bb_vars.get('DT_FILES') or "").split()
        if bb_vars.get('TEST_EXTRA_DTB'):
            dtbs.append(bb_vars['TEST_EXTRA_DTB'])
        aliases = dict(s.split(':', 1) for s in (bb_vars.get('TEST_DTB_SYMLINKS') or "").split())
        return sorted(dtbs), dict(sorted(aliases.items()))

    @staticmethod
    def _get_dtb_files(bb_vars):
        """Return a list of devicetree names and a dict of DTB aliases {alias: target DTB}

        The list should be used to check the dtb and conf nodes in the FIT image or its file.
        In addition to the entries from KERNEL_DEVICETREE, the external devicetrees, overlays
        and symlinks of the test recipe test-dtbs-as-ext are handled as well. The order
        matches the order of the nodes generated by kernel-fit-image.bbclass.
        """
        kernel_devicetree = bb_vars.get('KERNEL_DEVICETREE')
        ext_dtbs = []
        ext_aliases = {}
        if bb_vars.get('PREFERRED_PROVIDER_virtual/dtb') == FitImageTestCase.EXT_DTB_RECIPE:
            ext_dtbs, ext_aliases = FitImageTestCase._get_external_dtb_files(bb_vars)

        all_dtbs = []
        dtb_aliases = dict(ext_aliases)
        if kernel_devicetree:
            for dtb in kernel_devicetree.split():
                dtb_name = os.path.basename(dtb)
                mapped_name = FitImageTestCase._apply_dtbvendored(bb_vars, dtb)
                # External DTBs override kernel DTBs with the same file name.
                # The vendored configuration name is kept as an alias.
                if dtb_name in ext_dtbs or dtb_name in ext_aliases:
                    if mapped_name != dtb_name:
                        dtb_aliases[mapped_name] = ext_aliases.get(dtb_name, dtb_name)
                else:
                    all_dtbs.append(mapped_name)
        all_dtbs += ext_dtbs
        return (all_dtbs, dtb_aliases)

    @staticmethod
    def _get_loadables(bb_vars):
        """Return a list of loadable names"""
        loadables = []
        var_loadables = bb_vars.get('FIT_LOADABLES')
        if var_loadables:
            loadables += var_loadables.split()
        return loadables

    @staticmethod
    def _get_extra_configs(bb_vars):
        """Return a list of (conf, kernel, dtb image id) tuples for FIT_CONFIGS

        kernel is None for configurations referring to a devicetree overlay.
        """
        configs = (bb_vars.get('FIT_CONFIGS') or "").split()
        conf_kernels = bb_vars.get('FIT_CONFIG_KERNEL') or {}
        conf_dtbs = bb_vars.get('FIT_CONFIG_DTB') or {}
        _, dtb_aliases = FitImageTestCase._get_dtb_files(bb_vars)
        extra_configs = []
        for conf in configs:
            kernel = conf_kernels.get(conf) or "kernel-1"
            dtb = conf_dtbs.get(conf)
            if dtb:
                dtb = FitImageTestCase._apply_dtbvendored(bb_vars, dtb)
                # Configurations referring to a DTB alias refer to its target DTB image
                dtb = dtb_aliases.get(dtb, dtb)
                if dtb.endswith('.dtbo'):
                    kernel = None
            extra_configs.append((conf, kernel, dtb))
        return extra_configs

    def _is_req_dict_in_dict(self, found_dict, req_dict):
        """
        Check if all key-value pairs in the required dictionary are present in the found dictionary.

        This function recursively checks if the required dictionary (`req_dict`) is a subset of the found dictionary (`found_dict`).
        It supports nested dictionaries, strings, lists, and sets as values.

        Args:
            found_dict (dict): The dictionary to search within.
            req_dict (dict): The dictionary containing the required key-value pairs.
        """
        for key, value in req_dict.items():
            self.assertIn(key, found_dict)
            if isinstance(value, dict):
                self._is_req_dict_in_dict(found_dict[key], value)
            elif isinstance(value, str):
                self.assertIn(value, found_dict[key])
            elif isinstance(value, list):
                self.assertLessEqual(set(value), set(found_dict[key]))
            elif isinstance(value, set):
                self.assertLessEqual(value, found_dict[key])
            else:
                self.assertEqual(value, found_dict[key])

    def _check_its_file(self, bb_vars, its_file_path):
        """Check if the its file contains the expected sections and fields"""
        # print the its file for debugging
        if logging.DEBUG >= self.logger.level:
            with open(its_file_path) as its_file:
                self.logger.debug("its file: %s" % its_file.read())

        # Generate a list of expected paths in the its file
        req_its_paths, not_req_its_paths = self._get_req_its_paths(bb_vars)
        self.logger.debug("req_its_paths:\n%s\n" % pprint.pformat(req_its_paths, indent=4))
        self.logger.debug("not_req_its_paths:\n%s\n" % pprint.pformat(not_req_its_paths, indent=4))

        # Generate a dict of expected configuration signature nodes
        req_sigvalues_config = self._get_req_sigvalues_config(bb_vars)
        self.logger.debug("req_sigvalues_config:\n%s\n" % pprint.pformat(req_sigvalues_config, indent=4))

        # Generate a dict of expected image signature nodes
        req_sigvalues_image = self._get_req_sigvalues_image(bb_vars)
        self.logger.debug("req_sigvalues_image:\n%s\n" % pprint.pformat(req_sigvalues_image, indent=4))

        # Parse the its file for paths and signatures
        its_path = []
        its_paths = []
        linect = 0
        sigs = {}
        with open(its_file_path) as its_file:
            for line in its_file:
                linect += 1
                line = line.strip()
                if line.endswith('};'):
                    its_path.pop()
                elif line.endswith('{'):
                    its_path.append(line[:-1].strip())
                    its_paths.append(its_path[:])
                # kernel-fit-image uses signature-1, uboot-sign uses signature
                elif its_path and (its_path[-1] == 'signature-1' or its_path[-1] == 'signature'):
                    itsdotpath = '.'.join(its_path)
                    if not itsdotpath in sigs:
                        sigs[itsdotpath] = {}
                    if not '=' in line or not line.endswith(';'):
                        self.fail('Unexpected formatting in %s sigs section line %d:%s' % (its_file_path, linect, line))
                    key, value = line.split('=', 1)
                    sigs[itsdotpath][key.rstrip()] = value.lstrip().rstrip(';')

        # Check if all expected paths are found in the its file
        self.logger.debug("itspaths:\n%s\n" % pprint.pformat(its_paths, indent=4))
        for req_path in req_its_paths:
            if not req_path in its_paths:
                self.fail('Missing path in its file: %s (%s)' % (req_path, its_file_path))

        # check if all not expected paths are absent in the its file
        for not_req_path in not_req_its_paths:
            if not_req_path in its_paths:
                self.fail('Unexpected path found in its file: %s (%s)' % (not_req_path, its_file_path))

        # Check if all the expected singnature nodes (images and configurations) are found
        self.logger.debug("sigs:\n%s\n" % pprint.pformat(sigs, indent=4))
        if req_sigvalues_config or req_sigvalues_image:
            for its_path, values in sigs.items():
                if bb_vars.get('FIT_CONF_PREFIX', "conf-") in its_path:
                    reqsigvalues = req_sigvalues_config
                else:
                    reqsigvalues = req_sigvalues_image
                for reqkey, reqvalue in reqsigvalues.items():
                    value = values.get(reqkey, None)
                    if value is None:
                        self.fail('Missing key "%s" in its file signature section %s (%s)' % (reqkey, its_path, its_file_path))
                    self.assertEqual(value, reqvalue)

        # Generate a list of expected fields in the its file
        req_its_fields = self._get_req_its_fields(bb_vars)
        self.logger.debug("req_its_fields:\n%s\n" % pprint.pformat(req_its_fields, indent=4))

        # Check if all expected fields are in the its file
        if req_its_fields:
            field_index = 0
            field_index_last = len(req_its_fields) - 1
            found_all = False
            with open(its_file_path) as its_file:
                for line in its_file:
                    if req_its_fields[field_index] in line:
                        if field_index < field_index_last:
                            field_index += 1
                        else:
                            found_all = True
                            break
            self.assertTrue(found_all,
                "Fields in Image Tree Source File %s did not match, error in finding %s"
                % (its_file_path, req_its_fields[field_index]))

    def _check_fitimage(self, bb_vars, fitimage_path, uboot_tools_bindir):
        """Run dumpimage on the final FIT image and parse the output into a dict"""
        dumpimage_path = os.path.join(uboot_tools_bindir, 'dumpimage')
        cmd = '%s -l %s' % (dumpimage_path, fitimage_path)
        self.logger.debug("Analyzing output from dumpimage: %s" % cmd)
        dumpimage_result = runCmd(cmd)
        in_section = None
        sections = {}
        self.logger.debug("dumpimage output: %s" % dumpimage_result.output)
        for line in dumpimage_result.output.splitlines():
            # Find potentially hashed and signed sections
            if line.startswith((' Configuration', ' Image')):
                in_section = re.search(r'\((.*)\)', line).groups()[0]
            # Key value lines start with two spaces otherwise the section ended
            elif not line.startswith("  "):
                in_section = None
            # Handle key value lines of this section
            elif in_section:
                if not in_section in sections:
                    sections[in_section] = {}
                try:
                    key, value = line.split(':', 1)
                    key = key.strip()
                    value = value.strip()
                except ValueError as val_err:
                    # Handle multiple entries as e.g. for Loadables as a list
                    if key and line.startswith("   "):
                        value = sections[in_section][key] + "," + line.strip()
                    else:
                        raise ValueError(f"Error processing line: '{line}'. Original error: {val_err}")
                sections[in_section][key] = value

        # Check if the requested dictionary is a subset of the parsed dictionary
        req_sections, num_signatures = self._get_req_sections(bb_vars)
        self.logger.debug("req_sections: \n%s\n" % pprint.pformat(req_sections, indent=4))
        self.logger.debug("dumpimage sections: \n%s\n" % pprint.pformat(sections, indent=4))
        self._is_req_dict_in_dict(sections, req_sections)

        # Call the signing related checks if the function is provided by a inherited class
        self._check_signing(bb_vars, sections, req_sections, num_signatures, uboot_tools_bindir, fitimage_path)

    def _get_req_its_paths(self, bb_vars):
        self.logger.error("This function needs to be implemented")
        return ([], [])

    def _get_req_its_fields(self, bb_vars):
        self.logger.error("This function needs to be implemented")
        return []

    def _get_req_sigvalues_config(self, bb_vars):
        self.logger.error("This function needs to be implemented")
        return {}

    def _get_req_sigvalues_image(self, bb_vars):
        self.logger.error("This function needs to be implemented")
        return {}

    def _get_req_sections(self, bb_vars):
        self.logger.error("This function needs to be implemented")
        return ({}, 0)

    def _check_signing(self, bb_vars, sections, req_sections, num_signatures, uboot_tools_bindir, fitimage_path):
        """Verify the signatures in the FIT image."""
        self.fail("Function needs to be implemented by inheriting classes")

    def _bitbake_fit_image(self, bb_vars):
        """Bitbake the FIT image and return the paths to the its file and the FIT image"""
        self.fail("Function needs to be implemented by inheriting classes")

    def _test_fitimage(self, bb_vars):
        """Check if the its file and the FIT image are created and signed correctly"""
        fitimage_its_path, fitimage_path = self._bitbake_fit_image(bb_vars)
        self.assertExists(fitimage_its_path, "%s image tree source doesn't exist" % (fitimage_its_path))
        self.assertExists(fitimage_path, "%s FIT image doesn't exist" % (fitimage_path))

        self.logger.debug("Checking its: %s" % fitimage_its_path)
        self._check_its_file(bb_vars, fitimage_its_path)

        # Setup u-boot-tools-native
        uboot_tools_bindir = FitImageTestCase._setup_native('u-boot-tools-native')

        # Verify the FIT image
        self._check_fitimage(bb_vars, fitimage_path, uboot_tools_bindir)
        return fitimage_its_path, fitimage_path

class KernelFitImageBase(FitImageTestCase):
    """Test cases for the linux-yocto-fitimage recipe"""

    def _fit_get_bb_vars(self, additional_vars=[], flags=None):
        """Retrieve BitBake variables specific to the test case.

        Call the get_bb_vars_flags function once and get all variables needed by
        the test case. flags maps variable names to lists of flag names. The
        flags are returned as dict {flag name: value} for their variable name.
        """
        internal_used = {
            'DEPLOY_DIR_IMAGE',
            'FIT_CONF_DEFAULT',
            'FIT_CONF_DEFAULT_DTB',
            'FIT_CONF_MAPPINGS',
            'FIT_CONF_PREFIX',
            'FIT_CONFIGS',
            'FIT_DESC',
            'FIT_HASH_ALG',
            'FIT_KERNEL_COMP_ALG',
            'FIT_KERNELS',
            'FIT_LOADABLES',
            'FIT_OS',
            'FIT_SIGN_ALG',
            'FIT_SIGN_INDIVIDUAL',
            'FIT_UBOOT_ENV',
            'INITRAMFS_IMAGE_BUNDLE',
            'INITRAMFS_IMAGE_NAME',
            'INITRAMFS_IMAGE',
            'KERNEL_DEPLOYSUBDIR',
            'KERNEL_DEVICETREE',
            'KERNEL_DTBVENDORED',
            'KERNEL_FIT_LINK_NAME',
            'MACHINE',
            'PREFERRED_PROVIDER_virtual/dtb',
            'UBOOT_ARCH',
            'UBOOT_ENTRYPOINT',
            'UBOOT_LOADADDRESS',
            'UBOOT_MKIMAGE_KERNEL_TYPE',
            'UBOOT_MKIMAGE_SIGN_ARGS',
            'UBOOT_RD_ENTRYPOINT',
            'UBOOT_RD_LOADADDRESS',
            'UBOOT_SIGN_ENABLE',
            'UBOOT_SIGN_IMG_KEYNAME',
            'UBOOT_SIGN_KEYDIR',
            'UBOOT_SIGN_KEYNAME',
            'UBOOT_DTB_IMAGE',
            'UBOOT_FIT_ARM_TRUSTED_FIRMWARE',
            'UBOOT_FIT_ARM_TRUSTED_FIRMWARE_IMAGE',
            'UBOOT_FIT_ARM_TRUSTED_FIRMWARE_LOADADDRESS',
            'UBOOT_FIT_ARM_TRUSTED_FIRMWARE_ENTRYPOINT',
            'UBOOT_FIT_TEE',
            'UBOOT_FIT_TEE_IMAGE',
            'UBOOT_FIT_TEE_LOADADDRESS',
            'UBOOT_FIT_TEE_ENTRYPOINT',
            'FIT_KERNEL_SIGN_ENABLE',
            'FIT_KERNEL_SIGN_KEYNAME',
            'FIT_KERNEL_SIGN_IMG_KEYNAME',
        }
        bb_vars, bb_flags = get_bb_vars_flags([*internal_used, *additional_vars], flags, self.kernel_recipe)
        bb_vars = {var: val or None for var, val in bb_vars.items()}
        bb_vars.update(bb_flags)
        if bb_vars['PREFERRED_PROVIDER_virtual/dtb'] == FitImageTestCase.EXT_DTB_RECIPE:
            bb_vars.update(get_bb_vars(FitImageTestCase.EXT_DTB_VARS, FitImageTestCase.EXT_DTB_RECIPE))
        self.logger.debug("bb_vars: %s" % pprint.pformat(bb_vars, indent=4))
        return bb_vars

    def _config_add_kernel_classes(self, config):
        config += '# Use kernel-fit-extra-artifacts.bbclass for the creation of the vmlinux artifact' + os.linesep
        config += 'KERNEL_CLASSES = "kernel-fit-extra-artifacts"' + os.linesep
        return config

    @property
    def kernel_recipe(self):
        return "linux-yocto-fitimage"

    def _config_add_uboot_env(self, config):
        """Generate an u-boot environment

        Create a boot.cmd file that is packed into the FIT image as a source-able text file.
        Updates the configuration to include the boot.cmd file.
        """
        fit_uenv_file =  "boot.cmd"
        test_files_dir = "test-files"
        fit_uenv_path = os.path.join(self.builddir, test_files_dir, fit_uenv_file)

        config += '# Add an u-boot script to the fitImage' + os.linesep
        config += 'FIT_UBOOT_ENV = "%s"' % fit_uenv_file + os.linesep
        config += 'FILESEXTRAPATHS:prepend := "${TOPDIR}/%s:"' % test_files_dir + os.linesep
        config += 'SRC_URI:append:pn-%s = " file://${FIT_UBOOT_ENV}"' % self.kernel_recipe + os.linesep

        if not os.path.isdir(test_files_dir):
            os.makedirs(test_files_dir)
        self.logger.debug("Writing to: %s" % fit_uenv_path)
        with open(fit_uenv_path, "w") as f:
            f.write('echo "hello world"')

        return config

    def _bitbake_fit_image(self, bb_vars):
        """Bitbake the kernel and return the paths to the its file and the FIT image"""
        bitbake(self.kernel_recipe)

        # Find the right its file and the final fitImage and check if both files are available
        deploy_dir_image = bb_vars['DEPLOY_DIR_IMAGE']
        initramfs_image = bb_vars['INITRAMFS_IMAGE']
        initramfs_image_bundle = bb.utils.to_boolean(bb_vars['INITRAMFS_IMAGE_BUNDLE'])
        initramfs_image_name = bb_vars['INITRAMFS_IMAGE_NAME']
        kernel_fit_link_name = bb_vars['KERNEL_FIT_LINK_NAME']
        if not initramfs_image and not initramfs_image_bundle:
            fitimage_its_name = "fitImage-its-%s" % kernel_fit_link_name
            fitimage_name = "fitImage"
        elif initramfs_image and not initramfs_image_bundle:
            fitimage_its_name = "fitImage-its-%s-%s" % (initramfs_image_name, kernel_fit_link_name)
            fitimage_name = "fitImage-%s-%s" % (initramfs_image_name, kernel_fit_link_name)
        elif initramfs_image and initramfs_image_bundle:
            fitimage_its_name = "fitImage-its-%s-%s" % (initramfs_image_name, kernel_fit_link_name)
            fitimage_name = "fitImage"  # or fitImage-${KERNEL_IMAGE_LINK_NAME}${KERNEL_IMAGE_BIN_EXT}
        else:
            self.fail('Invalid configuration: INITRAMFS_IMAGE_BUNDLE = True and not INITRAMFS_IMAGE')
        kernel_deploysubdir = bb_vars['KERNEL_DEPLOYSUBDIR']
        if kernel_deploysubdir:
            fitimage_its_path = os.path.realpath(os.path.join(deploy_dir_image, kernel_deploysubdir, fitimage_its_name))
            fitimage_path = os.path.realpath(os.path.join(deploy_dir_image, kernel_deploysubdir, fitimage_name))
            setup_bin_dir = os.path.join(deploy_dir_image, kernel_deploysubdir)
        else:
            fitimage_its_path = os.path.realpath(os.path.join(deploy_dir_image, fitimage_its_name))
            fitimage_path = os.path.realpath(os.path.join(deploy_dir_image, fitimage_name))
            setup_bin_dir = deploy_dir_image
        # KERNEL_SETUP_BIN is declared in _MACHINE_SETTINGS for machines that are
        # expected to produce setup.bin (x86). Assert it was actually built so
        # that a missing artifact causes a hard failure instead of a silent skip.
        machine = bb_vars['MACHINE']
        expected_setup_bin = FitImageTestCase._MACHINE_SETTINGS.get(machine, {}).get('KERNEL_SETUP_BIN', '')
        if expected_setup_bin:
            setup_bin_path = os.path.join(setup_bin_dir, expected_setup_bin)
            self.assertExists(setup_bin_path, "Expected setup.bin artifact not found: %s" % setup_bin_path)
        bb_vars['KERNEL_SETUP_BIN'] = expected_setup_bin
        return (fitimage_its_path, fitimage_path)

    def _get_req_its_paths(self, bb_vars):
        """Generate a list of expected and a list of not expected paths in the its file

        Example:
            [
                ['/', 'images', 'kernel-1', 'hash-1'],
                ['/', 'images', 'kernel-1', 'signature-1'],
            ]
        """
        dtb_files, dtb_symlinks = FitImageTestCase._get_dtb_files(bb_vars)
        fit_sign_individual = bb.utils.to_boolean(bb_vars['FIT_SIGN_INDIVIDUAL'])
        fit_uboot_env = bb_vars['FIT_UBOOT_ENV']
        initramfs_image = bb_vars['INITRAMFS_IMAGE']
        initramfs_image_bundle = bb.utils.to_boolean(bb_vars['INITRAMFS_IMAGE_BUNDLE'])
        loadables = FitImageTestCase._get_loadables(bb_vars)
        uboot_sign_enable = bb.utils.to_boolean(bb_vars.get('FIT_KERNEL_SIGN_ENABLE'))

        # image nodes
        images = ['kernel-1']
        not_images = []

        if dtb_files:
            images += [ 'fdt-' + dtb for dtb in dtb_files ]

        if fit_uboot_env:
            images.append('bootscr-' + fit_uboot_env)
        else:
            not_images.append('bootscr-boot.cmd')

        # setup-1 is an x86-only section present when the kernel build emits
        # setup.bin.  KERNEL_SETUP_BIN must be set in bb_vars — either
        # explicitly in unit tests or injected by _bitbake_fit_image after
        # the build has completed and the deploy dir is populated.
        if bb_vars.get('KERNEL_SETUP_BIN'):
            images.append('setup-1')
        else:
            not_images.append('setup-1')

        if initramfs_image and not initramfs_image_bundle:
            images.append('ramdisk-1')
        else:
            not_images.append('ramdisk-1')

        if loadables:
            images += loadables

        # configuration nodes (one per DTB, symlink, and mappings)
        configurations = []
        if dtb_files:
            fit_conf_prefix = bb_vars['FIT_CONF_PREFIX']
            fit_conf_mappings = bb_vars.get('FIT_CONF_MAPPINGS', '')

            # Parse mappings to build configuration node names
            dtb_confs = {}
            dtb_extra_confs = []
            if fit_conf_mappings:
                for mapping in fit_conf_mappings.split():
                    mapping_type, dtb_name, alt_name = mapping.split(':')
                    if mapping_type == "dtb-conf":
                        dtb_confs[dtb_name] = alt_name
                    elif mapping_type == "dtb-extra-conf":
                        dtb_extra_confs.append((dtb_name, alt_name))
                    else:
                        self.fail("Invalid FIT_CONF_MAPPINGS type: %s" % mapping_type)

            # Generate configuration names based on DTBs and mappings
            for dtb in dtb_files:
                if dtb in dtb_confs:
                    # DTB is renamed via dtb-conf
                    configurations.append(fit_conf_prefix + dtb_confs[dtb])
                else:
                    # Default configuration name
                    configurations.append(fit_conf_prefix + dtb)

                # Add extra configurations for this DTB
                for dtb_extra_name, dtb_extra_alias in dtb_extra_confs:
                    if dtb == dtb_extra_name:
                        configurations.append(fit_conf_prefix + dtb_extra_alias)

            # Add symlink configurations with mapping support
            for dtb_symlink in dtb_symlinks:
                if dtb_symlink in dtb_confs:
                    # Symlink is renamed via dtb-conf
                    configurations.append(fit_conf_prefix + dtb_confs[dtb_symlink])
                else:
                    # Default configuration name for symlink
                    configurations.append(fit_conf_prefix + dtb_symlink)

                # Add extra configurations for this DTB symlink
                for dtb_extra_name, dtb_extra_alias in dtb_extra_confs:
                    if dtb_symlink == dtb_extra_name:
                        configurations.append(fit_conf_prefix + dtb_extra_alias)
        else:
            configurations = [bb_vars['FIT_CONF_PREFIX'] + '1']

        # Additional kernels and configurations
        images += (bb_vars.get('FIT_KERNELS') or "").split()
        configurations += [bb_vars['FIT_CONF_PREFIX'] + conf for conf, _, _ in FitImageTestCase._get_extra_configs(bb_vars)]

        # Create a list of paths for all image and configuration nodes
        req_its_paths = []
        for image in images:
            req_its_paths.append(['/', 'images', image, 'hash-1'])
            if uboot_sign_enable and fit_sign_individual:
                req_its_paths.append(['/', 'images', image, 'signature-1'])
        for configuration in configurations:
            if uboot_sign_enable:
                req_its_paths.append(['/', 'configurations', configuration, 'signature-1'])
            else:
                req_its_paths.append(['/', 'configurations', configuration, 'hash-1'])

        not_req_its_paths = []
        for image in not_images:
            not_req_its_paths.append(['/', 'images', image])

        return (req_its_paths, not_req_its_paths)

    def _get_req_its_fields(self, bb_vars):
        initramfs_image = bb_vars['INITRAMFS_IMAGE']
        initramfs_image_bundle = bb.utils.to_boolean(bb_vars['INITRAMFS_IMAGE_BUNDLE'])
        uboot_rd_loadaddress = bb_vars.get('UBOOT_RD_LOADADDRESS')
        uboot_rd_entrypoint = bb_vars.get('UBOOT_RD_ENTRYPOINT')

        its_field_check = [
            'description = "%s";' % bb_vars['FIT_DESC'],
            'description = "Linux kernel";',
            'type = "' + str(bb_vars['UBOOT_MKIMAGE_KERNEL_TYPE']) + '";',
            # 'compression = "' + str(bb_vars['FIT_KERNEL_COMP_ALG']) + '";', defined based on files in TMPDIR, not ideal...
            'data = /incbin/("linux.bin");',
            'arch = "' + str(bb_vars['UBOOT_ARCH']) + '";',
            'os = "%s";' % bb_vars['FIT_OS'],
            'load = <' + str(bb_vars['UBOOT_LOADADDRESS']) + '>;',
            'entry = <' + str(bb_vars['UBOOT_ENTRYPOINT']) + '>;',
        ]
        if initramfs_image and not initramfs_image_bundle:
            its_field_check.append('type = "ramdisk";')
            if uboot_rd_loadaddress:
                its_field_check.append("load = <%s>;" % uboot_rd_loadaddress)
            if uboot_rd_entrypoint:
                its_field_check.append("entry = <%s>;" % uboot_rd_entrypoint)

        fit_conf_default = bb_vars.get('FIT_CONF_DEFAULT')
        fit_conf_default_dtb = bb_vars.get('FIT_CONF_DEFAULT_DTB')
        fit_conf_prefix = bb_vars.get('FIT_CONF_PREFIX', "conf-")
        if fit_conf_default:
            its_field_check.append('default = "' + fit_conf_prefix + fit_conf_default + '";')
        elif fit_conf_default_dtb:
            its_field_check.append('default = "' + fit_conf_prefix + self._apply_dtbvendored(bb_vars, fit_conf_default_dtb) + '";')

        # configuration nodes (one per DTB and also one per symlink)
        dtb_files, dtb_symlinks = FitImageTestCase._get_dtb_files(bb_vars)
        if dtb_files:
            for dtb in dtb_files:
                # DTBO overlay configs do not include a kernel property
                if not dtb.endswith('.dtbo'):
                    its_field_check.append('kernel = "kernel-1";')
                its_field_check.append('fdt = "fdt-%s";' % dtb)
            for dtb, target in dtb_symlinks.items():
                its_field_check.append('kernel = "kernel-1";')
                its_field_check.append('fdt = "fdt-%s";' % target)

            if initramfs_image and not initramfs_image_bundle:
                its_field_check.append('ramdisk = "ramdisk-1";')
        else:
            its_field_check.append('kernel = "kernel-1";')
            if initramfs_image and not initramfs_image_bundle:
                its_field_check.append('ramdisk = "ramdisk-1";')

        # Additional configurations are emitted after the generated ones
        for _, kernel, dtb in FitImageTestCase._get_extra_configs(bb_vars):
            if kernel:
                its_field_check.append('kernel = "%s";' % kernel)
            if dtb:
                its_field_check.append('fdt = "fdt-%s";' % dtb)

        return its_field_check

    def _get_req_sigvalues_config(self, bb_vars):
        """Generate a dictionary of expected configuration signature nodes"""
        if not bb.utils.to_boolean(bb_vars.get('FIT_KERNEL_SIGN_ENABLE')):
            return {}
        sign_images = '"kernel"'
        dtb_files, _ = FitImageTestCase._get_dtb_files(bb_vars)
        if dtb_files:
            sign_images += ', "fdt"'
        if bb_vars['INITRAMFS_IMAGE'] and not bb.utils.to_boolean(bb_vars['INITRAMFS_IMAGE_BUNDLE']):
            sign_images += ', "ramdisk"'
        if bb_vars['FIT_UBOOT_ENV']:
            sign_images += ', "script"'
        if bb_vars.get('KERNEL_SETUP_BIN'):
            sign_images += ', "setup"'
        req_sigvalues_config = {
            'algo': '"%s,%s"' % (bb_vars['FIT_HASH_ALG'], bb_vars['FIT_SIGN_ALG']),
            'key-name-hint': '"%s"' % bb_vars['FIT_KERNEL_SIGN_KEYNAME'],
            'sign-images': sign_images,
        }
        return req_sigvalues_config

    def _get_req_sigvalues_image(self, bb_vars):
        """Generate a dictionary of expected image signature nodes"""
        if not bb.utils.to_boolean(bb_vars['FIT_SIGN_INDIVIDUAL']):
            return {}
        req_sigvalues_image = {
            'algo': '"%s,%s"' % (bb_vars['FIT_HASH_ALG'], bb_vars['FIT_SIGN_ALG']),
            'key-name-hint': '"%s"' % bb_vars['FIT_KERNEL_SIGN_IMG_KEYNAME'],
        }
        return req_sigvalues_image

    def _get_req_sections(self, bb_vars):
        """Generate a dictionary of expected sections in the output of dumpimage"""
        dtb_files, dtb_symlinks = FitImageTestCase._get_dtb_files(bb_vars)
        fit_hash_alg = bb_vars['FIT_HASH_ALG']
        fit_sign_alg = bb_vars['FIT_SIGN_ALG']
        fit_sign_individual = bb.utils.to_boolean(bb_vars['FIT_SIGN_INDIVIDUAL'])
        fit_uboot_env = bb_vars['FIT_UBOOT_ENV']
        initramfs_image = bb_vars['INITRAMFS_IMAGE']
        initramfs_image_bundle = bb.utils.to_boolean(bb_vars['INITRAMFS_IMAGE_BUNDLE'])
        loadables = FitImageTestCase._get_loadables(bb_vars)
        uboot_sign_enable = bb.utils.to_boolean(bb_vars['FIT_KERNEL_SIGN_ENABLE'])
        uboot_sign_img_keyname = bb_vars['FIT_KERNEL_SIGN_IMG_KEYNAME']
        uboot_sign_keyname = bb_vars['FIT_KERNEL_SIGN_KEYNAME']
        num_signatures = 0
        req_sections = {
            "kernel-1": {
                "Type": "Kernel Image",
                "OS": "Linux",
                "Load Address": bb_vars['UBOOT_LOADADDRESS'],
                "Entry Point": bb_vars['UBOOT_ENTRYPOINT'],
            }
        }
        # Create one section per DTB
        for dtb in dtb_files:
            req_sections['fdt-' + dtb] = {
                "Type": "Flat Device Tree",
            }
        # Add a script section if there is a script
        if fit_uboot_env:
            req_sections['bootscr-' + fit_uboot_env] = { "Type": "Script" }
        # Add the x86 setup section if present
        if bb_vars.get('KERNEL_SETUP_BIN'):
            req_sections['setup-1'] = { "Type": "x86 setup.bin" }
        # Add the initramfs
        if initramfs_image and not initramfs_image_bundle:
            req_sections['ramdisk-1'] = {
                "Type": "RAMDisk Image",
                "Load Address": bb_vars['UBOOT_RD_LOADADDRESS'],
                "Entry Point": bb_vars['UBOOT_RD_ENTRYPOINT']
            }
        # Create one section per loadable
        for loadable in loadables:
            loadaddress = bb_vars['FIT_LOADABLE_LOADADDRESS'][loadable]
            req_sections[loadable] = { "Load Address": loadaddress }
            entrypoint = bb_vars['FIT_LOADABLE_ENTRYPOINT'][loadable]
            if entrypoint:
                req_sections[loadable]['Entry Point'] = entrypoint
        # Create a configuration section for each DTB
        if dtb_files:
            for dtb in dtb_files + list(dtb_symlinks):
                conf_name = bb_vars['FIT_CONF_PREFIX'] + dtb
                # Configuration nodes of DTB symlinks refer to the DTB the symlink points to
                real_dtb = dtb_symlinks.get(dtb, dtb)
                # dtb overlays do not refer to a kernel (yet?)
                if dtb.endswith('.dtbo'):
                    req_sections[conf_name] = {
                        "FDT": 'fdt-' + real_dtb,
                    }
                else:
                    req_sections[conf_name] = {
                        "Kernel": "kernel-1",
                        "FDT": 'fdt-' + real_dtb,
                    }
                if initramfs_image and not initramfs_image_bundle:
                    req_sections[conf_name]['Init Ramdisk'] = "ramdisk-1"
                if loadables:
                    req_sections[conf_name]['Loadables'] = ",".join(loadables)
        else:
            conf_name = bb_vars['FIT_CONF_PREFIX'] +  '1'
            req_sections[conf_name] = {
                "Kernel": "kernel-1"
            }
            if initramfs_image and not initramfs_image_bundle:
                req_sections[conf_name]['Init Ramdisk'] = "ramdisk-1"
            if loadables:
                req_sections[conf_name]['Loadables'] = ",".join(loadables)

        # Additional kernels and configurations
        for kernel in (bb_vars.get('FIT_KERNELS') or "").split():
            req_sections[kernel] = { "Type": "Kernel Image" }
        for conf, kernel, dtb in FitImageTestCase._get_extra_configs(bb_vars):
            conf_name = bb_vars['FIT_CONF_PREFIX'] + conf
            req_sections[conf_name] = {}
            if kernel:
                req_sections[conf_name]['Kernel'] = kernel
            if dtb:
                req_sections[conf_name]['FDT'] = 'fdt-' + dtb

        # Add signing related properties if needed
        if uboot_sign_enable:
            for section in req_sections:
                if section.startswith(bb_vars['FIT_CONF_PREFIX']):
                    req_sections[section]['Sign algo'] = "%s,%s:%s" % (fit_hash_alg, fit_sign_alg, uboot_sign_keyname)
                    num_signatures += 1
                elif fit_sign_individual:
                    req_sections[section]['Hash algo'] = fit_hash_alg
                    req_sections[section]['Sign algo'] = "%s,%s:%s" % (fit_hash_alg, fit_sign_alg, uboot_sign_img_keyname)
                    num_signatures += 1
                else:
                    req_sections[section]['Hash algo'] = fit_hash_alg
        return (req_sections, num_signatures)

    def _check_signing(self, bb_vars, sections, req_sections, num_signatures, uboot_tools_bindir, fitimage_path):
        """Verify the signature nodes in the FIT image"""
        if bb.utils.to_boolean(bb_vars['FIT_KERNEL_SIGN_ENABLE']):
            self.logger.debug("Verifying signatures in the FIT image")
        else:
            self.logger.debug("FIT image is not signed. Signature verification is not needed.")
            return

        fit_hash_alg = bb_vars['FIT_HASH_ALG']
        fit_sign_alg = bb_vars['FIT_SIGN_ALG']
        uboot_sign_keyname = bb_vars['FIT_KERNEL_SIGN_KEYNAME']
        uboot_sign_img_keyname = bb_vars['FIT_KERNEL_SIGN_IMG_KEYNAME']
        deploy_dir_image = bb_vars['DEPLOY_DIR_IMAGE']
        kernel_deploysubdir = bb_vars['KERNEL_DEPLOYSUBDIR']
        fit_sign_individual = bb.utils.to_boolean(bb_vars['FIT_SIGN_INDIVIDUAL'])
        fit_hash_alg_len = FitImageTestCase.MKIMAGE_HASH_LENGTHS[fit_hash_alg]
        fit_sign_alg_len = FitImageTestCase.MKIMAGE_SIGNATURE_LENGTHS[fit_sign_alg]
        dtb_files, dtb_symlinks = FitImageTestCase._get_dtb_files(bb_vars)
        all_dtb_names = set(dtb_files) | set(dtb_symlinks)
        # The public key is always injected into UBOOT_DTB_IMAGE (-K flag in
        # uboot-sign.bbclass concat_dtb).  For DTB-based configurations, the
        # same key is also injected into each per-configuration DTB, so either
        # file works.  For configurations without a matching DTB file (e.g.
        # conf-1 on x86), UBOOT_DTB_IMAGE is the only option.
        uboot_dtb_image = bb_vars.get('UBOOT_DTB_IMAGE')
        uboot_dtb_path_default = os.path.join(deploy_dir_image, uboot_dtb_image) if uboot_dtb_image else None
        for section, values in sections.items():
            # Configuration nodes are always signed with UBOOT_SIGN_KEYNAME (if UBOOT_SIGN_ENABLE = True)
            if section.startswith(bb_vars['FIT_CONF_PREFIX']):
                sign_algo = values.get('Sign algo', None)
                req_sign_algo = "%s,%s:%s" % (fit_hash_alg, fit_sign_alg, uboot_sign_keyname)
                self.assertEqual(sign_algo, req_sign_algo, 'Signature algorithm for %s not expected value' % section)
                sign_value = values.get('Sign value', None)
                self.assertEqual(len(sign_value), fit_sign_alg_len, 'Signature value for section %s not expected length' % section)
                dtb_file_name = section.replace(bb_vars['FIT_CONF_PREFIX'], '')
                if dtb_file_name in all_dtb_names:
                    # Use the per-configuration DTB (public key is also injected there)
                    dtb_path = os.path.join(deploy_dir_image, dtb_file_name)
                    if kernel_deploysubdir:
                        dtb_path = os.path.join(deploy_dir_image, kernel_deploysubdir, dtb_file_name)
                    # External devicetrees created by devicetree.bbclass are in a subfolder and have priority
                    dtb_path_ext = os.path.join(deploy_dir_image, "devicetree", dtb_file_name)
                    if os.path.exists(dtb_path_ext):
                        dtb_path = dtb_path_ext
                elif uboot_dtb_path_default:
                    # No per-config DTB (e.g. conf-1 on x86): use the U-Boot DTB
                    # which always gets the public key injected via -K in concat_dtb
                    dtb_path = uboot_dtb_path_default
                else:
                    # No key-holding DTB is available (e.g. qemux86-64 has no
                    # UBOOT_DTB_BINARY so concat_dtb never injects the public
                    # key anywhere).  The signature algo/key-name/value checks
                    # above already ran; the cryptographic fit_check_sign step
                    # is not possible without a DTB containing the public key.
                    self.logger.debug(
                        "Skipping fit_check_sign for section %s: no UBOOT_DTB_IMAGE "
                        "available to carry the public key on MACHINE=%s"
                        % (section, bb_vars.get('MACHINE', '?')))
                    continue
                self._verify_fit_image_signature(uboot_tools_bindir, fitimage_path, dtb_path, section)
            else:
                # Image nodes always need a hash which gets indirectly signed by the config signature
                hash_algo = values.get('Hash algo', None)
                self.assertEqual(hash_algo, fit_hash_alg)
                hash_value = values.get('Hash value', None)
                self.assertEqual(len(hash_value), fit_hash_alg_len, 'Hash value for section %s not expected length' % section)
                # Optionally, if FIT_SIGN_INDIVIDUAL = True also the image nodes have a signature (which is redundant but possible)
                if fit_sign_individual:
                    sign_algo = values.get('Sign algo', None)
                    req_sign_algo = "%s,%s:%s" % (fit_hash_alg, fit_sign_alg, uboot_sign_img_keyname)
                    self.assertEqual(sign_algo, req_sign_algo, 'Signature algorithm for %s not expected value' % section)
                    sign_value = values.get('Sign value', None)
                    self.assertEqual(len(sign_value), fit_sign_alg_len, 'Signature value for section %s not expected length' % section)

        # Search for the string passed to mkimage in each signed section of the FIT image.
        # Looks like mkimage supports to add a comment but does not support to read it back.
        a_comment = FitImageTestCase._get_uboot_mkimage_sign_args(bb_vars['UBOOT_MKIMAGE_SIGN_ARGS'])
        self.logger.debug("a_comment: %s" % a_comment)
        if a_comment:
            found_comments = FitImageTestCase._find_string_in_bin_file(fitimage_path, a_comment)
            self.assertEqual(found_comments, num_signatures, "Expected %d signed and commented (%s) sections in the fitImage." %
                             (num_signatures, a_comment))

class KernelFitImageRecipeTests(KernelFitImageBase):
    """Test cases for the kernel-fit-image bbclass"""

    def test_fit_image(self):
        """
        Summary:     Check if FIT image and Image Tree Source (its) are built
                     and the Image Tree Source has the correct fields.
        Expected:    1. fitImage and fitImage-its can be built
                     2. The type, load address, entrypoint address and
                     default values of kernel and ramdisk are as expected
                     in the Image Tree Source. Not all the fields are tested,
                     only the key fields that wont vary between different
                     architectures.
                     3. The load address and (if defined) entrypoint address
                     of each loadable are as expected in the Image Tree Source.
        Product:     oe-core
        Author:      Usama Arif <usama.arif@arm.com>
        """
        machine = self._get_machine_or_skip()
        config = """
KERNEL_IMAGETYPE = "Image"

# RAM disk variables including load address and entrypoint for kernel and RAM disk
IMAGE_FSTYPES += "cpio.gz"
INITRAMFS_IMAGE = "core-image-minimal"
# core-image-minimal is used as initramfs here, drop the rootfs suffix
IMAGE_NAME_SUFFIX:pn-core-image-minimal = ""
UBOOT_RD_LOADADDRESS = "0x88000000"
UBOOT_RD_ENTRYPOINT = "0x88000000"
UBOOT_LOADADDRESS = "0x80080000"
UBOOT_ENTRYPOINT = "0x80080000"
FIT_DESC = "A model description"
FIT_CONF_PREFIX = "foo-"
# Use the linux.bin kernel image as loadable file to avoid building other components
FIT_LOADABLES = "loadable1 loadable2"
FIT_LOADABLE_FILENAME[loadable1] = "linux.bin"
FIT_LOADABLE_LOADADDRESS[loadable1] = "0x86000000"
FIT_LOADABLE_TYPE[loadable1] = "firmware"
FIT_LOADABLE_FILENAME[loadable2] = "linux.bin"
FIT_LOADABLE_LOADADDRESS[loadable2] = "0x87000000"
FIT_LOADABLE_TYPE[loadable2] = "firmware"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["KERNEL_DEVICETREE", "FIT_CONF_DEFAULT_DTB"])
        config = self._config_add_kernel_classes(config)
        self.write_config(config)
        loadables = ['loadable1', 'loadable2']
        bb_vars = self._fit_get_bb_vars(flags={'FIT_LOADABLE_ENTRYPOINT': loadables,
                                               'FIT_LOADABLE_LOADADDRESS': loadables})
        self._gen_atf_tee_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)

    def test_fit_image_multiple_kernels(self):
        """
        Summary:     Check FIT_KERNELS, FIT_CONFIGS and FIT_CONF_DEFAULT
        Expected:    The additional kernel image nodes and the configurations
                     referring to them are present and the default
                     configuration is the one selected by FIT_CONF_DEFAULT.
        """
        machine = self._get_machine_or_skip()
        config = """
KERNEL_IMAGETYPE = "Image"
UBOOT_LOADADDRESS = "0x80080000"
UBOOT_ENTRYPOINT = "0x80080000"
# Use the linux.bin of virtual/kernel for the additional kernels to avoid building another kernel
FIT_KERNELS = "kernel-2 kernel-3"
FIT_KERNEL_RECIPE[kernel-2] = "virtual/kernel"
FIT_KERNEL_DESCRIPTION[kernel-2] = "Second Linux kernel"
# kernel-3 is handled like a prebuilt kernel
FIT_KERNEL_FILENAME[kernel-3] = "linux.bin"
FIT_KERNEL_LOADADDRESS[kernel-3] = "0x90080000"
FIT_KERNEL_ENTRYPOINT[kernel-3] = "0x90080000"
FIT_CONFIGS = "second third"
FIT_CONFIG_KERNEL[second] = "kernel-2"
FIT_CONFIG_KERNEL[third] = "kernel-3"
FIT_CONF_DEFAULT = "second"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["KERNEL_DEVICETREE"])
        config = self._config_add_kernel_classes(config)
        self.write_config(config)
        configs = ['second', 'third']
        bb_vars = self._fit_get_bb_vars(flags={'FIT_CONFIG_KERNEL': configs, 'FIT_CONFIG_DTB': configs})
        self._gen_atf_tee_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)

    def test_get_compatible_from_dtb(self):
        """Test the oe.fitimage.get_compatible_from_dtb function

        1. bitbake test-dtbs-as-ext
        2. Check if symlink_points_below returns the path to the DTB
        3. Check if the expected compatible string is found by get_compatible_from_dtb()
        """
        DTB_RECIPE = "test-dtbs-as-ext"
        DTB_FILE = "test-ext.dtb"
        DTB_SYMLINK = "test-ext-alias.dtb"
        DTBO_FILE = "test-overlay.dtbo"
        EXPECTED_COMP = ["oe-selftest,test-ext"]

        machine = self._get_machine_or_skip()
        self.write_config("")

        # Provide the fdtget command called by get_compatible_from_dtb
        dtc_bindir = FitImageTestCase._setup_native('dtc-native')
        fdtget_path = os.path.join(dtc_bindir, "fdtget")
        self.assertExists(fdtget_path)

        # bitbake an external DTB with a symlink to it and a DTB overlay
        bitbake(DTB_RECIPE)
        deploy_dir_image = get_bb_var("DEPLOY_DIR_IMAGE", DTB_RECIPE)
        devicetree_dir = os.path.join(deploy_dir_image, "devicetree")
        dtb_path = os.path.join(devicetree_dir, DTB_FILE)
        dtb_alias_path = os.path.join(devicetree_dir, DTB_SYMLINK)
        dtbo_file = os.path.join(devicetree_dir, DTBO_FILE)
        self.assertExists(dtb_path)
        self.assertExists(dtb_alias_path)
        self.assertExists(dtbo_file)

        # Test symlink_points_below
        linked_dtb = oe.fitimage.symlink_points_below(dtb_alias_path, devicetree_dir)
        self.assertEqual(linked_dtb, DTB_FILE)

        # Check if get_compatible_from_dtb finds the expected compatible string in the DTBs
        comp = oe.fitimage.get_compatible_from_dtb(dtb_path, fdtget_path)
        self.assertEqual(comp, EXPECTED_COMP)
        comp_alias = oe.fitimage.get_compatible_from_dtb(dtb_alias_path, fdtget_path)
        self.assertEqual(comp_alias, EXPECTED_COMP)
        # The alias is a symlink, therefore the compatible string is equal
        self.assertEqual(comp_alias, comp)

    def _test_fit_image_ext_dtb(self, dtbvendored):
        """Build a FIT image with the machine's kernel DTBs and the DTBs of test-dtbs-as-ext

        On machines with more than one kernel DTB, test-dtbs-as-ext also provides a DTB
        with the name of the last kernel DTB, which overrides the kernel DTB.
        An additional FIT_CONFIGS configuration refers to a KERNEL_DEVICETREE entry
        or, without kernel DTBs, to an external DTB.
        """
        machine = self._get_machine_or_skip()
        kernel_devicetree = self._get_machine_settings(machine).get("KERNEL_DEVICETREE", "").split()
        if dtbvendored and not kernel_devicetree:
            self.skipTest("Machine %s does not provide a KERNEL_DEVICETREE" % machine)

        config = """
KERNEL_DTBVENDORED = %s
# Add external devicetrees, an overlay and a symlink which do not need kernel sources
PREFERRED_PROVIDER_virtual/dtb = "test-dtbs-as-ext"
""" % ("True" if dtbvendored else "False")
        # Keep at least one kernel DTB, let test-dtbs-as-ext override the last one
        override_dtb = None
        if len(kernel_devicetree) > 1:
            override_dtb = kernel_devicetree[-1]
            config += 'TEST_EXTRA_DTB = "%s"\n' % os.path.basename(override_dtb)
            config += 'FIT_CONF_DEFAULT_DTB = "%s"\n' % override_dtb
            config = self._config_add_machine_settings(config, machine, keys=["KERNEL_DEVICETREE"])
        else:
            config = self._config_add_machine_settings(config, machine, keys=["KERNEL_DEVICETREE", "FIT_CONF_DEFAULT_DTB"])
        # FIT_CONFIG_DTB accepts KERNEL_DEVICETREE entries, also overridden ones
        config += 'FIT_CONFIGS = "extra-conf"\n'
        config += 'FIT_CONFIG_DTB[extra-conf] = "%s"\n' % (override_dtb or (kernel_devicetree or ["test-ext.dtb"])[0])
        config = self._config_add_kernel_classes(config)
        config = self._config_add_uboot_env(config)
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars(flags={'FIT_CONFIG_KERNEL': ['extra-conf'],
                                               'FIT_CONFIG_DTB': ['extra-conf']})
        self._gen_atf_tee_dummy_images(bb_vars)
        its_path, _ = self._test_fitimage(bb_vars)

        if override_dtb:
            # The generic checks rely on _get_dtb_files, check the override explicitly
            dtb_name = os.path.basename(override_dtb)
            conf_name = self._apply_dtbvendored(bb_vars, override_dtb)
            with open(its_path) as f:
                its = f.read()
            self.assertEqual(its.count("fdt-%s {" % dtb_name), 1)
            if conf_name != dtb_name:
                self.assertNotIn("fdt-%s {" % conf_name, its)
            conf = re.search(r'%s \{([^{}]*)' % re.escape(bb_vars['FIT_CONF_PREFIX'] + conf_name), its)
            self.assertIsNotNone(conf, "Missing configuration for %s" % conf_name)
            self.assertIn('fdt = "fdt-%s";' % dtb_name, conf.group(1))
            # Only configurations of external DTBs get a compatible property
            self.assertIn('compatible = ', conf.group(1))

    def test_fit_image_ext_dtb_dtbo(self):
        """
        Summary:     Check kernel DTBs combined with external DTBs with KERNEL_DTBVENDORED = False
        Expected:    1) its and FIT image are built successfully
                     2) The kernel DTBs of the machine (if any) and the external devicetree,
                        overlay and symlink are in the its file and the FIT image
                     3) On machines with more than one kernel DTB, an external DTB overrides
                        the last kernel DTB.
        """
        self._test_fit_image_ext_dtb(False)

    def test_fit_image_ext_dtb_vendored(self):
        """
        Summary:     Check kernel DTBs combined with external DTBs with KERNEL_DTBVENDORED = True
        Expected:    1) its and FIT image are built successfully
                     2) The vendored kernel DTBs and the external DTBs are in the FIT image
                     3) On machines with more than one kernel DTB, an external DTB overrides
                        the last kernel DTB. Its vendored configuration is kept and refers
                        to the external DTB.
        """
        self._test_fit_image_ext_dtb(True)

    def test_sign_fit_image_configurations(self):
        """
        Summary:     Check if FIT image and Image Tree Source (its) are created
                     and the configuration nodes are signed correctly.
        Expected:    1) its and FIT image are built successfully
                     2) Scanning the its file indicates signing is enabled
                        as requested by UBOOT_SIGN_ENABLE
                     3) Dumping the FIT image indicates signature values
                        are present (only for the configuration nodes as
                        FIT_SIGN_INDIVIDUAL is disabled)
                     4) Verify the FIT image contains the comments passed via
                        UBOOT_MKIMAGE_SIGN_ARGS once per configuration node.
        """
        machine = self._get_machine_or_skip()
        # Generate a configuration section which gets included into the local.conf file
        config = """
# Enable creation of fitImage
UBOOT_SIGN_ENABLE = True
UBOOT_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_SIGN_KEYNAME = "dev"
UBOOT_MKIMAGE_SIGN_ARGS = "-c 'a smart comment'"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["KERNEL_DEVICETREE", "FIT_CONF_DEFAULT_DTB"])
        config = self._config_add_kernel_classes(config)
        config = self._config_add_uboot_env(config)
        self.write_config(config)

        # Retrieve some variables from bitbake
        bb_vars = self._fit_get_bb_vars([
            'FIT_KEY_GENRSA_ARGS',
            'FIT_KEY_REQ_ARGS',
            'FIT_KEY_SIGN_PKCS',
            'FIT_SIGN_NUMBITS',
            'UBOOT_SIGN_KEYDIR',
        ])

        self._gen_signing_key(bb_vars)
        self._gen_atf_tee_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)

    def test_sign_fit_image_individual(self):
        """
        Summary:     Check if FIT image and Image Tree Source (its) are created
                     and all nodes are signed correctly.
        Expected:    1) its and FIT image are built successfully
                     2) Scanning the its file indicates signing is enabled
                        as requested by UBOOT_SIGN_ENABLE
                     3) Dumping the FIT image indicates signature values
                        are present (including for images as enabled via
                        FIT_SIGN_INDIVIDUAL)
                        This also implies that FIT_GENERATE_KEYS = True works.
                     4) Verify the FIT image contains the comments passed via
                        UBOOT_MKIMAGE_SIGN_ARGS once per image and per
                        configuration node.
        Note:        This test is mostly for backward compatibility.
                     The recommended approach is to sign the configuration nodes
                     which include also the hashes of all the images. Signing
                     all the images individually is therefore redundant.
        Product:     oe-core
        Author:      Paul Eggleton <paul.eggleton@microsoft.com> based upon
                     work by Usama Arif <usama.arif@arm.com>
        """
        machine = self._get_machine_or_skip()
        # Generate a configuration section which gets included into the local.conf file
        config = """
# Enable creation of fitImage
UBOOT_SIGN_ENABLE = True
FIT_GENERATE_KEYS = True
UBOOT_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_SIGN_IMG_KEYNAME = "img-oe-selftest"
UBOOT_SIGN_KEYNAME = "cfg-oe-selftest"
FIT_SIGN_INDIVIDUAL = True
UBOOT_MKIMAGE_SIGN_ARGS = "-c 'a smart comment'"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["KERNEL_DEVICETREE"])
        config = self._config_add_kernel_classes(config)
        config = self._config_add_uboot_env(config)
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()

        # Ensure new keys are generated and FIT_GENERATE_KEYS = True is tested
        bitbake("kernel-signing-keys-native -c compile -f")

        self._gen_atf_tee_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)

    def test_fit_image_sign_initramfs(self):
        """
        Summary:     Verifies the content of the initramfs node in the FIT Image Tree Source (its)
                     The FIT settings are set by the test case.
                     The machine used is qemuarm.
        Expected:    1. The ITS is generated with initramfs support
                     2. All the fields in the kernel node are as expected (matching the
                        conf settings)
                     3. The kernel is included in all the available configurations and
                        its hash is included in the configuration signature

        Product:     oe-core
        Author:      Abdellatif El Khlifi <abdellatif.elkhlifi@arm.com>
        """

        machine = self._get_machine_or_skip()
        config = """
INITRAMFS_IMAGE = "core-image-minimal-initramfs"
INITRAMFS_SCRIPTS = ""
UBOOT_SIGN_ENABLE = True
UBOOT_SIGN_KEYNAME = "qemuarmkey"
UBOOT_SIGN_KEYDIR ?= "${DEPLOY_DIR_IMAGE}"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
UBOOT_RD_LOADADDRESS = "0x88000000"
UBOOT_RD_ENTRYPOINT = "0x88000000"
UBOOT_DTB_LOADADDRESS = "0x82000000"
UBOOT_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
UBOOT_MKIMAGE_KERNEL_TYPE = "kernel"
UBOOT_EXTLINUX = "0"
KERNEL_IMAGETYPE_REPLACEMENT = "zImage"
FIT_KERNEL_COMP_ALG = "none"
FIT_HASH_ALG = "sha256"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["KERNEL_DEVICETREE", "UBOOT_MACHINE", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        config = self._config_add_kernel_classes(config)
        config = self._config_add_uboot_env(config)
        self.write_config(config)

        # Retrieve some variables from bitbake
        bb_vars = self._fit_get_bb_vars([
            'FIT_KEY_GENRSA_ARGS',
            'FIT_KEY_REQ_ARGS',
            'FIT_KEY_SIGN_PKCS',
            'FIT_SIGN_NUMBITS',
            'UBOOT_SIGN_KEYDIR',
        ])

        self._gen_signing_key(bb_vars)
        self._gen_atf_tee_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)

    def test_fit_image_sign_initramfs_bundle(self):
        """
        Summary:     Verifies the content of the initramfs bundle node in the FIT Image Tree Source (its)
                     The FIT settings are set by the test case.
                     The machine used is qemuarm.
        Expected:    1. The ITS is generated with initramfs bundle support
                     2. All the fields in the kernel node are as expected (matching the
                        conf settings)
                     3. The kernel is included in all the available configurations and
                        its hash is included in the configuration signature

        Product:     oe-core
        Author:      Abdellatif El Khlifi <abdellatif.elkhlifi@arm.com>
        """

        machine = self._get_machine_or_skip()
        config = """
INITRAMFS_IMAGE_BUNDLE = True
INITRAMFS_IMAGE = "core-image-minimal-initramfs"
INITRAMFS_SCRIPTS = ""
UBOOT_SIGN_ENABLE = True
UBOOT_SIGN_KEYNAME = "qemuarmkey"
UBOOT_SIGN_KEYDIR ?= "${DEPLOY_DIR_IMAGE}"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
UBOOT_DTB_LOADADDRESS = "0x88000000"
UBOOT_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
UBOOT_MKIMAGE_KERNEL_TYPE = "kernel"
UBOOT_EXTLINUX = "0"
KERNEL_IMAGETYPE_REPLACEMENT = "zImage"
FIT_KERNEL_COMP_ALG = "none"
FIT_HASH_ALG = "sha256"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["KERNEL_DEVICETREE", "UBOOT_MACHINE", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        config = self._config_add_kernel_classes(config)
        config = self._config_add_uboot_env(config)
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()
        self._gen_signing_key(bb_vars)
        self._gen_atf_tee_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)

class FitImagePyTests(KernelFitImageBase):
    """Test cases for the fitimage.py module without calling bitbake"""

    def _test_fitimage_py(self, bb_vars_overrides=None):
        topdir = os.path.join(os.environ['BUILDDIR'])
        fitimage_its_path = os.path.join(topdir, self._testMethodName + '.its')

        # Provide variables without calling bitbake
        bb_vars = {
            # image-fitimage.conf
            'FIT_ADDRESS_CELLS': "1",
            'FIT_CONF_DEFAULT': "",
            'FIT_CONF_DEFAULT_DTB': "",
            'FIT_CONF_MAPPINGS': "",
            'FIT_CONF_PREFIX': "conf-",
            'FIT_CONFIGS': "",
            'FIT_DESC': "Kernel fitImage for a dummy distro",
            'FIT_GENERATE_KEYS': "0",
            'FIT_HASH_ALG': "sha256",
            'FIT_KERNELS': "",
            'FIT_KEY_GENRSA_ARGS': "-F4",
            'FIT_KEY_REQ_ARGS': "-batch -new",
            'FIT_KEY_SIGN_PKCS': "-x509",
            'FIT_LOADABLES': "",
            'FIT_LINUX_BIN': "linux.bin",
            'FIT_OS': "linux",
            'FIT_PAD_ALG': "pkcs-1.5",
            'FIT_SIGN_ALG': "rsa3072",
            'FIT_SIGN_INDIVIDUAL': "0",
            'FIT_SIGN_NUMBITS': "3072",
            'FIT_SUPPORTED_INITRAMFS_FSTYPES': "cpio.lz4 cpio.lzo cpio.lzma cpio.xz cpio.zst cpio.gz ext2.gz cpio",
            'FIT_UBOOT_ENV': "",
            # kernel.bbclass
            'UBOOT_ENTRYPOINT': "0x20008000",
            'UBOOT_LOADADDRESS': "0x20008000",
            'INITRAMFS_IMAGE': "",
            'INITRAMFS_IMAGE_BUNDLE': "",
            # kernel-uboot.bbclass
            'FIT_KERNEL_COMP_ALG': "gzip",
            'UBOOT_MKIMAGE_KERNEL_TYPE': "kernel",
            # uboot-config.bbclass
            'UBOOT_MKIMAGE_DTCOPTS': "",
            'UBOOT_MKIMAGE': "uboot-mkimage",
            'UBOOT_MKIMAGE_SIGN': "uboot-mkimage",
            'UBOOT_MKIMAGE_SIGN_ARGS': "",
            'FIT_KERNEL_SIGN_ENABLE': "0",
            'UBOOT_SIGN_KEYDIR': None,
            'UBOOT_SIGN_KEYNAME': None,
            'UBOOT_SIGN_IMG_KEYNAME': None,
            # others
            'MACHINE': "qemux86-64",
            'UBOOT_ARCH': "x86",
            'HOST_PREFIX': "x86_64-poky-linux-",
            # x86 kernels produce a setup.bin section; set to the file name to
            # enable it, or to "" / omit the key to suppress it.
            'KERNEL_SETUP_BIN': 'setup1.bin',
            # test-dtbs-as-ext
            'DT_FILES': "test-ext.dtb test-overlay.dtbo",
            'TEST_DTB_SYMLINKS': "test-ext-alias.dtb:test-ext.dtb",
            'TEST_EXTRA_DTB': "",
        }
        if bb_vars_overrides:
            bb_vars.update(bb_vars_overrides)
            if logging.DEBUG >= self.logger.level:
                debug_output = "\n".join([f"{key} = {value}" for key, value in bb_vars_overrides.items()])
                self.logger.debug("bb_vars overrides:\n%s" % debug_output)

        root_node = oe.fitimage.ItsNodeRootKernel(
            bb_vars["FIT_DESC"], bb_vars["FIT_ADDRESS_CELLS"],
            bb_vars['HOST_PREFIX'], bb_vars['UBOOT_ARCH'], bb_vars['FIT_OS'],
            bb_vars["FIT_CONF_PREFIX"],
            bb.utils.to_boolean(bb_vars['FIT_KERNEL_SIGN_ENABLE']), bb_vars["UBOOT_SIGN_KEYDIR"],
            bb_vars["UBOOT_MKIMAGE"], bb_vars["UBOOT_MKIMAGE_DTCOPTS"],
            bb_vars["UBOOT_MKIMAGE_SIGN"], bb_vars["UBOOT_MKIMAGE_SIGN_ARGS"],
            bb_vars['FIT_HASH_ALG'], bb_vars['FIT_SIGN_ALG'], bb_vars['FIT_PAD_ALG'],
            bb_vars['UBOOT_SIGN_KEYNAME'],
            bb.utils.to_boolean(bb_vars['FIT_SIGN_INDIVIDUAL']), bb_vars['UBOOT_SIGN_IMG_KEYNAME']
        )

        root_node.fitimage_emit_section_kernel("kernel-1", "linux.bin", "none",
            bb_vars.get('UBOOT_LOADADDRESS'), bb_vars.get('UBOOT_ENTRYPOINT'),
            bb_vars.get('UBOOT_MKIMAGE_KERNEL_TYPE'), bb_vars.get("UBOOT_ENTRYSYMBOL")
        )

        for kernel in bb_vars['FIT_KERNELS'].split():
            root_node.fitimage_emit_section_kernel(kernel, "linux-%s.bin" % kernel, "none",
                bb_vars.get('UBOOT_LOADADDRESS'), bb_vars.get('UBOOT_ENTRYPOINT'),
                bb_vars.get('UBOOT_MKIMAGE_KERNEL_TYPE'))

        dtb_files, dtb_symlinks = FitImageTestCase._get_dtb_files(bb_vars)
        for dtb in dtb_files:
            root_node.fitimage_emit_section_dtb(dtb, os.path.join("a-dir", dtb),
                bb_vars.get("UBOOT_DTB_LOADADDRESS"), bb_vars.get("UBOOT_DTBO_LOADADDRESS"))

        for dtb_symlink, dtb_target in dtb_symlinks.items():
            root_node.fitimage_emit_section_dtb_alias(dtb_symlink, os.path.join("a-dir", dtb_target))

        if bb_vars.get('FIT_UBOOT_ENV'):
            root_node.fitimage_emit_section_boot_script(
                "bootscr-" + bb_vars['FIT_UBOOT_ENV'], bb_vars['FIT_UBOOT_ENV'])

        if bb_vars.get('KERNEL_SETUP_BIN'):
            root_node.fitimage_emit_section_setup("setup-1", bb_vars['KERNEL_SETUP_BIN'])

        if bb_vars.get('INITRAMFS_IMAGE') and not bb.utils.to_boolean(bb_vars.get("INITRAMFS_IMAGE_BUNDLE")):
            root_node.fitimage_emit_section_ramdisk("ramdisk-1", "a-dir/a-initramfs-1",
                "core-image-minimal-initramfs",
                bb_vars.get("UBOOT_RD_LOADADDRESS"), bb_vars.get("UBOOT_RD_ENTRYPOINT"))

        loadables = FitImageTestCase._get_loadables(bb_vars)
        for loadable in loadables:
            root_node.fitimage_emit_section_loadable(loadable,
                "a-dir/loadable-%s" % loadable,
                "loadable-type")

        root_node.fitimage_emit_section_config(bb_vars['FIT_CONF_DEFAULT_DTB'], bb_vars.get('FIT_CONF_MAPPINGS'))
        conf_kernels = bb_vars.get('FIT_CONFIG_KERNEL') or {}
        conf_dtbs = bb_vars.get('FIT_CONFIG_DTB') or {}
        for conf in bb_vars['FIT_CONFIGS'].split():
            conf_dtb = conf_dtbs.get(conf)
            if conf_dtb:
                conf_dtb = FitImageTestCase._apply_dtbvendored(bb_vars, conf_dtb)
            root_node.fitimage_emit_section_config_custom(conf, conf_kernels.get(conf), conf_dtb)
        if bb_vars['FIT_CONF_DEFAULT']:
            root_node.fitimage_set_default_config(bb_vars['FIT_CONF_DEFAULT'])
        root_node.write_its_file(fitimage_its_path)

        self.assertExists(fitimage_its_path, "%s image tree source doesn't exist" % (fitimage_its_path))
        with open(fitimage_its_path) as its_file:
            default_lines = [line for line in its_file if line.strip().startswith("default = ")]
        self.assertEqual(len(default_lines), 1, "Expected exactly one default configuration: %s" % default_lines)
        self.logger.debug("Checking its: %s" % fitimage_its_path)
        self._check_its_file(bb_vars, fitimage_its_path)

    def _test_fitimage_py_fatal(self, bb_vars_overrides, expected_msg):
        """Expect bb.fatal() with a message containing expected_msg

        Capturing the log also keeps the expected error out of the test log.
        """
        with self.assertLogs('BitBake.Main', level='CRITICAL') as logs, \
                self.assertRaises(BBHandledException):
            self._test_fitimage_py(bb_vars_overrides)
        self.assertIn(expected_msg, "\n".join(logs.output))

    def test_fitimage_py_default(self):
        self._test_fitimage_py()

    def test_fitimage_py_default_dtb(self):
        bb_vars_overrides = {
            'KERNEL_DEVICETREE': "one.dtb two.dtb three.dtb",
            'FIT_CONF_DEFAULT_DTB': "two.dtb"
        }
        self._test_fitimage_py(bb_vars_overrides)

    def test_fitimage_py_conf_mappings(self):
        """Test FIT_CONF_MAPPINGS functionality with dtb-conf and dtb-extra-conf"""
        bb_vars_overrides = {
            'KERNEL_DEVICETREE': "am335x-bonegreen.dtb am335x-boneblack.dtb beaglebone.dtb",
            'FIT_CONF_MAPPINGS': "dtb-extra-conf:am335x-bonegreen.dtb:bonegreen.dtb dtb-conf:am335x-boneblack.dtb:bbblack",
            'FIT_CONF_DEFAULT_DTB': "bbblack"
        }
        self._test_fitimage_py(bb_vars_overrides)

    def test_fitimage_py_conf_mappings_with_alias(self):
        """Test FIT_CONF_MAPPINGS with external DTB aliases (symlinks)"""
        bb_vars_overrides = {
            'PREFERRED_PROVIDER_virtual/dtb': "test-dtbs-as-ext",
            'FIT_CONF_MAPPINGS': "dtb-conf:test-ext-alias.dtb:ext-alias-renamed dtb-extra-conf:test-ext.dtb:ext-extra",
        }
        self._test_fitimage_py(bb_vars_overrides)

    def test_fitimage_py_conf_mappings_unused_error(self):
        """Test that unused FIT_CONF_MAPPINGS cause a fatal error"""
        bb_vars_overrides = {
            'KERNEL_DEVICETREE': "am335x-bonegreen.dtb am335x-boneblack.dtb",
            'FIT_CONF_MAPPINGS': "dtb-conf:nonexistent.dtb:renamed",
        }

        # This should raise an exception because the mapping references a non-existent DTB
        self._test_fitimage_py_fatal(bb_vars_overrides, "not matched with any DTB")

    def test_fitimage_py_conf_extra_mappings_unused_error(self):
        """Test that unused dtb-extra-conf mappings cause a fatal error"""
        bb_vars_overrides = {
            'KERNEL_DEVICETREE': "am335x-bonegreen.dtb",
            'FIT_CONF_MAPPINGS': "dtb-extra-conf:nonexistent.dtb:extra-conf",
        }

        # This should raise an exception because the extra-conf mapping references a non-existent DTB
        self._test_fitimage_py_fatal(bb_vars_overrides, "not matched with any DTB")

    def test_fitimage_py_conf_loadables(self):
        """Test FIT_LOADABLES basic functionality"""
        bb_vars_overrides = {
            'FIT_LOADABLES': "my-loadable",
        }
        self._test_fitimage_py(bb_vars_overrides)

    def test_fitimage_py_conf_os(self):
        """Test FIT_OS functionality"""
        bb_vars_overrides = {
            'FIT_OS': "efi",
        }
        self._test_fitimage_py(bb_vars_overrides)

    def test_fitimage_py_multiple_kernels(self):
        """Test FIT_KERNELS, FIT_CONFIGS and FIT_CONF_DEFAULT"""
        bb_vars_overrides = {
            'KERNEL_DEVICETREE': "one.dtb two.dtb",
            'FIT_CONF_DEFAULT_DTB': "one.dtb",
            'FIT_KERNELS': "kernel-rt",
            'FIT_CONFIGS': "rt rt-two default-two",
            'FIT_CONFIG_KERNEL': {'rt': "kernel-rt", 'rt-two': "kernel-rt"},
            'FIT_CONFIG_DTB': {'rt-two': "two.dtb", 'default-two': "two.dtb"},
            'FIT_CONF_DEFAULT': "rt-two",
        }
        self._test_fitimage_py(bb_vars_overrides)

    def test_fitimage_py_multiple_kernels_dtb_alias(self):
        """Test FIT_CONFIG_DTB referring to an external DTB symlink and an overlay"""
        bb_vars_overrides = {
            'PREFERRED_PROVIDER_virtual/dtb': "test-dtbs-as-ext",
            'FIT_KERNELS': "kernel-rt",
            'FIT_CONFIGS': "rt overlay",
            'FIT_CONFIG_KERNEL': {'rt': "kernel-rt"},
            'FIT_CONFIG_DTB': {'rt': "test-ext-alias.dtb", 'overlay': "test-overlay.dtbo"},
        }
        self._test_fitimage_py(bb_vars_overrides)

    def test_fitimage_py_multiple_kernels_overlay_error(self):
        """Test that FIT_CONFIG_KERNEL combined with a devicetree overlay causes a fatal error"""
        bb_vars_overrides = {
            'PREFERRED_PROVIDER_virtual/dtb': "test-dtbs-as-ext",
            'FIT_KERNELS': "kernel-rt",
            'FIT_CONFIGS': "rt",
            'FIT_CONFIG_KERNEL': {'rt': "kernel-rt"},
            'FIT_CONFIG_DTB': {'rt': "test-overlay.dtbo"},
        }
        self._test_fitimage_py_fatal(bb_vars_overrides, "device tree overlay")

    def test_fitimage_py_multiple_kernels_unknown_kernel_error(self):
        """Test that FIT_CONFIG_KERNEL referring to an unknown kernel causes a fatal error"""
        bb_vars_overrides = {
            'FIT_CONFIGS': "rt",
            'FIT_CONFIG_KERNEL': {'rt': "kernel-rt"},
        }
        self._test_fitimage_py_fatal(bb_vars_overrides, "unknown kernel")

    def test_fitimage_py_multiple_kernels_unknown_dtb_error(self):
        """Test that FIT_CONFIG_DTB referring to an unknown DTB causes a fatal error"""
        bb_vars_overrides = {
            'FIT_CONFIGS': "rt",
            'FIT_CONFIG_DTB': {'rt': "unknown.dtb"},
        }
        self._test_fitimage_py_fatal(bb_vars_overrides, "unknown DTB")

    def test_fitimage_py_multiple_kernels_config_collision_error(self):
        """Test that a FIT_CONFIGS entry colliding with a generated configuration causes a fatal error"""
        bb_vars_overrides = {
            'FIT_CONFIGS': "1",
        }
        self._test_fitimage_py_fatal(bb_vars_overrides, "already exists")

    def test_fitimage_py_multiple_kernels_kernel_1_error(self):
        """Test that a FIT_KERNELS entry colliding with kernel-1 causes a fatal error"""
        bb_vars_overrides = {
            'FIT_KERNELS': "kernel-1",
        }
        self._test_fitimage_py_fatal(bb_vars_overrides, "already exists")

    def test_fitimage_py_multiple_kernels_image_collision_error(self):
        """Test that a FIT_KERNELS entry colliding with another image node causes a fatal error"""
        bb_vars_overrides = {
            'FIT_KERNELS': "my-loadable",
            'FIT_LOADABLES': "my-loadable",
        }
        self._test_fitimage_py_fatal(bb_vars_overrides, "already exists")

    def test_fitimage_py_conf_default_unknown_error(self):
        """Test that FIT_CONF_DEFAULT referring to an unknown configuration causes a fatal error"""
        bb_vars_overrides = {
            'FIT_CONF_DEFAULT': "nonexistent",
        }
        self._test_fitimage_py_fatal(bb_vars_overrides, "does not exist")

class UBootFitImageTests(FitImageTestCase):
    """Test cases for the uboot-sign bbclass"""

    BOOTLOADER_RECIPE = "virtual/bootloader"

    def _fit_get_bb_vars(self, additional_vars=[], flags=None):
        """Get bb_vars as needed by _test_sign_fit_image

        Call the get_bb_vars_flags function once and get all variables needed by
        the test case. flags maps variable names to lists of flag names. The
        flags are returned as dict {flag name: value} for their variable name.
        """
        internal_used = {
            'DEPLOY_DIR_IMAGE',
            'FIT_HASH_ALG',
            'FIT_KEY_GENRSA_ARGS',
            'FIT_KEY_REQ_ARGS',
            'FIT_KEY_SIGN_PKCS',
            'FIT_SIGN_ALG',
            'FIT_SIGN_INDIVIDUAL',
            'FIT_SIGN_NUMBITS',
            'MACHINE',
            'SPL_DTB_BINARY',
            'SPL_DTB_IMAGE',
            'SPL_MKIMAGE_SIGN_ARGS',
            'SPL_SIGN_ENABLE',
            'SPL_SIGN_KEYNAME',
            'SPL_SIGN_INDIVIDUAL',
            'SPL_SIGN_CONF',
            'TOPDIR',
            'UBOOT_ARCH',
            'UBOOT_DTB_BINARY',
            'UBOOT_DTB_IMAGE',
            'UBOOT_FIT_ARM_TRUSTED_FIRMWARE_ENTRYPOINT',
            'UBOOT_FIT_ARM_TRUSTED_FIRMWARE_IMAGE',
            'UBOOT_FIT_ARM_TRUSTED_FIRMWARE_LOADADDRESS',
            'UBOOT_FIT_ARM_TRUSTED_FIRMWARE',
            'UBOOT_FIT_CONF_DESC',
            'UBOOT_FIT_CONF_FIRMWARE',
            'UBOOT_FIT_CONF_LOADABLES',
            'UBOOT_FIT_CONF_USER_LOADABLES',
            'UBOOT_FIT_CONFIGURATIONS',
            'UBOOT_FIT_DESC',
            'UBOOT_FIT_HASH_ALG',
            'UBOOT_FIT_LOADABLES',
            'UBOOT_FIT_SIGN_ALG',
            'UBOOT_FIT_TEE_ENTRYPOINT',
            'UBOOT_FIT_TEE_IMAGE',
            'UBOOT_FIT_TEE_LOADADDRESS',
            'UBOOT_FIT_TEE',
            'UBOOT_FIT_UBOOT_ENTRYPOINT',
            'UBOOT_FIT_UBOOT_LOADADDRESS',
            'UBOOT_FIT_USER_SETTINGS',
            'UBOOT_FITIMAGE_ENABLE',
            'UBOOT_NODTB_BINARY',
            'UBOOT_SIGN_ENABLE',
            'UBOOT_SIGN_IMG_KEYNAME',
            'UBOOT_SIGN_KEYDIR',
            'UBOOT_SIGN_KEYNAME',
        }
        bb_vars, bb_flags = get_bb_vars_flags(list(internal_used | set(additional_vars)), flags,
                                              UBootFitImageTests.BOOTLOADER_RECIPE)
        bb_vars.update(bb_flags)
        self.logger.debug("bb_vars: %s" % pprint.pformat(bb_vars, indent=4))
        return bb_vars

    # The varflags describing each UBOOT_FIT_LOADABLES entry
    UBOOT_FIT_LOADABLE_FLAGS = [
        'UBOOT_FIT_LOADABLE_ARCH',
        'UBOOT_FIT_LOADABLE_COMPRESSION',
        'UBOOT_FIT_LOADABLE_DESCRIPTION',
        'UBOOT_FIT_LOADABLE_ENTRYPOINT',
        'UBOOT_FIT_LOADABLE_FILENAME',
        'UBOOT_FIT_LOADABLE_LOADADDRESS',
        'UBOOT_FIT_LOADABLE_OS',
        'UBOOT_FIT_LOADABLE_TYPE',
    ]

    # dumpimage names of the image types used by the UBOOT_FIT_LOADABLES tests
    UBOOT_FIT_LOADABLE_TYPE_NAMES = {
        'firmware': 'Firmware',
        'standalone': 'Standalone Program',
    }

    @staticmethod
    def _get_uboot_loadables(bb_vars):
        """Return the image node names in UBOOT_FIT_LOADABLES"""
        return (bb_vars.get('UBOOT_FIT_LOADABLES') or '').split()

    @staticmethod
    def _get_uboot_loadable_settings(bb_vars, loadable):
        """Return the settings of an UBOOT_FIT_LOADABLES image, defaults applied as by the class"""
        def flag(var, default=None):
            return (bb_vars.get(var) or {}).get(loadable) or default
        return {
            'filename': flag('UBOOT_FIT_LOADABLE_FILENAME'),
            'loadaddress': flag('UBOOT_FIT_LOADABLE_LOADADDRESS'),
            'entrypoint': flag('UBOOT_FIT_LOADABLE_ENTRYPOINT'),
            'type': flag('UBOOT_FIT_LOADABLE_TYPE', 'firmware'),
            'arch': flag('UBOOT_FIT_LOADABLE_ARCH', bb_vars['UBOOT_ARCH']),
            'os': flag('UBOOT_FIT_LOADABLE_OS'),
            'compression': flag('UBOOT_FIT_LOADABLE_COMPRESSION', 'none'),
            'description': flag('UBOOT_FIT_LOADABLE_DESCRIPTION', '%s loadable' % loadable),
        }

    # The varflags describing each UBOOT_FIT_CONFIGURATIONS entry
    UBOOT_FIT_CONFIGURATION_FLAGS = [
        'UBOOT_FIT_CONFIGURATION_DESCRIPTION',
        'UBOOT_FIT_CONFIGURATION_FIRMWARE',
        'UBOOT_FIT_CONFIGURATION_LOADABLES',
    ]

    @staticmethod
    def _get_uboot_configurations(bb_vars):
        """Return the configuration node names: the default one, then UBOOT_FIT_CONFIGURATIONS"""
        return ['conf'] + (bb_vars.get('UBOOT_FIT_CONFIGURATIONS') or '').split()

    @staticmethod
    def _get_uboot_configuration_settings(bb_vars, configuration):
        """Return the settings of an UBOOT_FIT_CONFIGURATIONS entry, defaults applied as by the class"""
        def flag(var, default=None):
            return (bb_vars.get(var) or {}).get(configuration) or default
        return {
            'description': flag('UBOOT_FIT_CONFIGURATION_DESCRIPTION', configuration),
            'firmware': flag('UBOOT_FIT_CONFIGURATION_FIRMWARE'),
            'loadables': flag('UBOOT_FIT_CONFIGURATION_LOADABLES', '').split(),
        }

    def _gen_uboot_loadable_dummy_images(self, bb_vars):
        """Generate dummy files for the UBOOT_FIT_LOADABLES images"""
        for loadable in UBootFitImageTests._get_uboot_loadables(bb_vars):
            filename = UBootFitImageTests._get_uboot_loadable_settings(bb_vars, loadable)['filename']
            self.assertTrue(os.path.isabs(filename),
                            "The test images need an absolute UBOOT_FIT_LOADABLE_FILENAME[%s]" % loadable)
            with open(filename, 'wb') as f:
                f.write(os.urandom(256))

    def _bitbake_fit_image(self, bb_vars):
        """Bitbake the bootloader and return the paths to the its file and the FIT image"""
        machine = bb_vars['MACHINE']
        # Some boards (e.g. pine64_plus/sunxi arm64) require a BL31 binary at
        # compile time for binman regardless of which capability the test requested
        # or whether the U-Boot FIT image exposes an ATF node.  The '_bl31_image'
        # top-level key in _MACHINE_SETTINGS marks this build-time dependency.
        bl31_path = FitImageTestCase._MACHINE_SETTINGS.get(machine, {}).get('_bl31_image', '')
        if bl31_path:
            bl31_resolved = bl31_path.replace('${TOPDIR}', bb_vars['TOPDIR'])
            # Always (re)generate the ELF dummy so that a prior call to
            # _gen_atf_tee_dummy_images (which writes random bytes to the
            # same path) does not leave a non-ELF file here.  Binman on
            # boards such as RK3399 parses BL31 as ELF to extract load/entry
            # addresses, so a plain random binary fails with "Magic number
            # does not match".  An ELF file also works for sunxi which treats
            # BL31 as a raw binary concatenation.
            self.logger.debug("Creating fake BL31 ELF at %s" % bl31_resolved)
            FitImageTestCase._gen_elf64_dummy(bl31_resolved)
            self.append_config('EXTRA_OEMAKE:append:pn-u-boot = " BL31=%s"' % bl31_resolved)

        bitbake(UBootFitImageTests.BOOTLOADER_RECIPE)

        deploy_dir_image = bb_vars['DEPLOY_DIR_IMAGE']
        fitimage_its_path = os.path.join(deploy_dir_image, "u-boot-its-%s" % machine)
        fitimage_path = os.path.join(deploy_dir_image, "u-boot-fitImage-%s" % machine)
        return (fitimage_its_path, fitimage_path)

    def _get_req_its_paths(self, bb_vars):
        # image nodes
        images = [ 'uboot', 'fdt',  ]
        if bb.utils.to_boolean(bb_vars['UBOOT_FIT_TEE'], False):
            images.append('tee')
        if bb.utils.to_boolean(bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE'], False):
            images.append('atf')
        images += UBootFitImageTests._get_uboot_loadables(bb_vars)
        # if bb_vars['UBOOT_FIT_USER_SETTINGS']:

        # configuration nodes
        configurations = UBootFitImageTests._get_uboot_configurations(bb_vars)

        spl_sign_enable = bb.utils.to_boolean(bb_vars['SPL_SIGN_ENABLE'], False)
        spl_sign_individual = spl_sign_enable and bb.utils.to_boolean(bb_vars['SPL_SIGN_INDIVIDUAL'], False)
        spl_sign_conf = spl_sign_enable and bb.utils.to_boolean(bb_vars['SPL_SIGN_CONF'], False)

        # Create a list of paths for all image and configuration nodes
        req_its_paths = []
        not_req_its_paths = []
        for image in images:
            req_its_paths.append(['/', 'images', image])
            if spl_sign_individual:
                req_its_paths.append(['/', 'images', image, 'signature'])
            else:
                not_req_its_paths.append(['/', 'images', image, 'signature'])
            if spl_sign_conf:
                req_its_paths.append(['/', 'images', image, 'hash-1'])
            else:
                not_req_its_paths.append(['/', 'images', image, 'hash-1'])
        for configuration in configurations:
            req_its_paths.append(['/', 'configurations', configuration])
            if spl_sign_conf:
                req_its_paths.append(['/', 'configurations', configuration, 'signature'])
            else:
                not_req_its_paths.append(['/', 'configurations', configuration, 'signature'])
        return (req_its_paths, not_req_its_paths)

    def _get_req_its_fields(self, bb_vars):
        loadables = ["uboot"]
        its_field_check = [
            'description = "%s";' % bb_vars['UBOOT_FIT_DESC'],
            'description = "U-Boot image";',
            'data = /incbin/("%s");' % bb_vars['UBOOT_NODTB_BINARY'],
            'type = "standalone";',
            'os = "u-boot";',
            'arch = "%s";' % bb_vars['UBOOT_ARCH'],
            'compression = "none";',
            'load = <%s>;' % bb_vars['UBOOT_FIT_UBOOT_LOADADDRESS'],
            'entry = <%s>;' % bb_vars['UBOOT_FIT_UBOOT_ENTRYPOINT'],
            'description = "U-Boot FDT";',
            'data = /incbin/("%s");' % bb_vars['UBOOT_DTB_BINARY'],
            'type = "flat_dt";',
            'arch = "%s";' % bb_vars['UBOOT_ARCH'],
            'compression = "none";',
        ]
        if bb.utils.to_boolean(bb_vars['UBOOT_FIT_TEE'], False):
            its_field_check += [
                'description = "Trusted Execution Environment";',
                'data = /incbin/("%s");' % bb_vars['UBOOT_FIT_TEE_IMAGE'],
                'type = "tee";',
                'arch = "%s";' % bb_vars['UBOOT_ARCH'],
                'os = "tee";',
                'load = <%s>;' % bb_vars['UBOOT_FIT_TEE_LOADADDRESS'],
                'entry = <%s>;' % bb_vars['UBOOT_FIT_TEE_ENTRYPOINT'],
                'compression = "none";',
            ]
            loadables.append("tee")
        if bb.utils.to_boolean(bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE'], False):
            its_field_check += [
                'description = "ARM Trusted Firmware";',
                'data = /incbin/("%s");' % bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE_IMAGE'],
                'type = "firmware";',
                'arch = "%s";' % bb_vars['UBOOT_ARCH'],
                'os = "arm-trusted-firmware";',
                'load = <%s>;' % bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE_LOADADDRESS'],
                'entry = <%s>;' % bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE_ENTRYPOINT'],
                'compression = "none";',
            ]
            loadables.insert(0, "atf")
        for loadable in UBootFitImageTests._get_uboot_loadables(bb_vars):
            settings = UBootFitImageTests._get_uboot_loadable_settings(bb_vars, loadable)
            its_field_check += [
                '%s {' % loadable,
                'description = "%s";' % settings['description'],
                'data = /incbin/("%s");' % settings['filename'],
                'type = "%s";' % settings['type'],
                'arch = "%s";' % settings['arch'],
            ]
            if settings['os']:
                its_field_check.append('os = "%s";' % settings['os'])
            its_field_check.append('load = <%s>;' % settings['loadaddress'])
            if settings['entrypoint']:
                its_field_check.append('entry = <%s>;' % settings['entrypoint'])
            its_field_check.append('compression = "%s";' % settings['compression'])
        loadables += (bb_vars.get('UBOOT_FIT_CONF_LOADABLES') or '').split()
        its_field_check += [
            'default = "conf";',
            'description = "%s";' % bb_vars['UBOOT_FIT_CONF_DESC'],
            'loadables = "%s";' % '", "'.join(loadables),
            'fdt = "fdt";',
        ]
        if bb.utils.to_boolean(bb_vars['SPL_SIGN_ENABLE'], False) and bb.utils.to_boolean(bb_vars['SPL_SIGN_CONF'], False):
            sign_images = []
            if bb_vars.get('UBOOT_FIT_CONF_FIRMWARE'):
                sign_images.append("firmware")
            sign_images += ["loadables", "fdt"]
            its_field_check.append('sign-images = "%s";' % '", "'.join(sign_images))
        for configuration in UBootFitImageTests._get_uboot_configurations(bb_vars)[1:]:
            settings = UBootFitImageTests._get_uboot_configuration_settings(bb_vars, configuration)
            its_field_check += [
                '%s {' % configuration,
                'description = "%s";' % settings['description'],
            ]
            sign_images = []
            if settings['firmware']:
                its_field_check.append('firmware = "%s";' % settings['firmware'])
                sign_images.append("firmware")
            its_field_check.append('loadables = "%s";' % '", "'.join(settings['loadables']))
            sign_images.append("loadables")
            if bb.utils.to_boolean(bb_vars['SPL_SIGN_ENABLE'], False) and bb.utils.to_boolean(bb_vars['SPL_SIGN_CONF'], False):
                its_field_check.append('sign-images = "%s";' % '", "'.join(sign_images))
        return its_field_check

    def _get_req_sigvalues_config(self, bb_vars):
        # The "conf" node does not match FIT_CONF_PREFIX, so a configuration
        # signature (SPL_SIGN_CONF) is checked against _get_req_sigvalues_image
        return {}

    def _get_req_sigvalues_image(self, bb_vars):
        if not bb.utils.to_boolean(bb_vars['SPL_SIGN_ENABLE'], False):
            return {}
        req_sigvalues_image = {
            'algo': '"%s,%s"' % (bb_vars['UBOOT_FIT_HASH_ALG'], bb_vars['UBOOT_FIT_SIGN_ALG']),
            'key-name-hint': '"%s"' % bb_vars['SPL_SIGN_KEYNAME'],
        }
        return req_sigvalues_image

    def _get_req_sections(self, bb_vars):
        """Generate the expected output of dumpimage for beaglebone targets

        The dict generated by this function is supposed to be compared against
        the dict which is generated by the _dump_fitimage function.
        """
        loadables = ['uboot']
        req_sections = {
            "uboot": {
                "Type": "Standalone Program",
                "Load Address": bb_vars['UBOOT_FIT_UBOOT_LOADADDRESS'],
                "Entry Point": bb_vars['UBOOT_FIT_UBOOT_ENTRYPOINT'],
            },
            "fdt": {
                "Type": "Flat Device Tree",
            }
        }
        if bb.utils.to_boolean(bb_vars['UBOOT_FIT_TEE'], False):
            loadables.append("tee")
            req_sections['tee'] = {
                "Type": "Trusted Execution Environment Image",
                # "Load Address": bb_vars['UBOOT_FIT_TEE_LOADADDRESS'], not printed by mkimage?
                # "Entry Point": bb_vars['UBOOT_FIT_TEE_ENTRYPOINT'], not printed by mkimage?
            }
        if bb.utils.to_boolean(bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE'], False):
            loadables.insert(0, "atf")
            req_sections['atf'] = {
                "Type": "Firmware",
                "Load Address": bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE_LOADADDRESS'],
                # "Entry Point": bb_vars['UBOOT_FIT_ARM_TRUSTED_FIRMWARE_ENTRYPOINT'], not printed by mkimage?
            }
        for loadable in UBootFitImageTests._get_uboot_loadables(bb_vars):
            settings = UBootFitImageTests._get_uboot_loadable_settings(bb_vars, loadable)
            req_sections[loadable] = {
                "Load Address": settings['loadaddress'],
            }
            type_name = UBootFitImageTests.UBOOT_FIT_LOADABLE_TYPE_NAMES.get(settings['type'])
            if type_name:
                req_sections[loadable]["Type"] = type_name
            # dumpimage prints the entry point of standalone images, not of firmware ones
            if settings['entrypoint'] and settings['type'] == 'standalone':
                req_sections[loadable]["Entry Point"] = settings['entrypoint']
        loadables += (bb_vars.get('UBOOT_FIT_CONF_LOADABLES') or '').split()
        req_sections["conf"] = {
            "Kernel": "unavailable",
            "FDT": "fdt",
            "Loadables": ','.join(loadables),
        }
        configurations = UBootFitImageTests._get_uboot_configurations(bb_vars)
        for configuration in configurations[1:]:
            settings = UBootFitImageTests._get_uboot_configuration_settings(bb_vars, configuration)
            req_sections[configuration] = {
                "Description": settings['description'],
                "Kernel": "unavailable",
                "Loadables": ','.join(settings['loadables']),
            }
            if settings['firmware']:
                req_sections[configuration]["Firmware"] = settings['firmware']

        # Add signing related properties if needed
        uboot_fit_hash_alg = bb_vars['UBOOT_FIT_HASH_ALG']
        uboot_fit_sign_alg = bb_vars['UBOOT_FIT_SIGN_ALG']
        spl_sign_enable = bb.utils.to_boolean(bb_vars['SPL_SIGN_ENABLE'], False)
        spl_sign_keyname = bb_vars['SPL_SIGN_KEYNAME']
        spl_sign_conf = bb.utils.to_boolean(bb_vars['SPL_SIGN_CONF'], False)
        spl_sign_individual = bb.utils.to_boolean(bb_vars['SPL_SIGN_INDIVIDUAL'], False)
        num_signatures = 0
        if spl_sign_enable:
            for section in req_sections:
                if section in configurations:
                    if spl_sign_conf:
                        req_sections[section]['Sign algo'] = "%s,%s:%s" % \
                            (uboot_fit_hash_alg, uboot_fit_sign_alg, spl_sign_keyname)
                        num_signatures += 1
                else:
                    if spl_sign_conf:
                        req_sections[section]['Hash algo'] = uboot_fit_hash_alg
                    elif spl_sign_individual:
                        req_sections[section]['Sign algo'] = "%s,%s:%s" % \
                            (uboot_fit_hash_alg, uboot_fit_sign_alg, spl_sign_keyname)
                        num_signatures += 1
        return (req_sections, num_signatures)

    def  _check_signing(self, bb_vars, sections, req_sections, num_signatures, uboot_tools_bindir, fitimage_path):
        if bb.utils.to_boolean(bb_vars['UBOOT_FITIMAGE_ENABLE'], False) and bb.utils.to_boolean(bb_vars['SPL_SIGN_ENABLE'], False):
            self.logger.debug("Verifying signatures in the FIT image")
        else:
            self.logger.debug("FIT image is not signed. Signature verification is not needed.")
            return

        uboot_fit_hash_alg = bb_vars['UBOOT_FIT_HASH_ALG']
        uboot_fit_sign_alg = bb_vars['UBOOT_FIT_SIGN_ALG']
        spl_sign_keyname = bb_vars['SPL_SIGN_KEYNAME']
        fit_sign_alg_len = FitImageTestCase.MKIMAGE_SIGNATURE_LENGTHS[uboot_fit_sign_alg]
        for section, values in sections.items():
            # Configuration nodes are always signed with UBOOT_SIGN_KEYNAME (if UBOOT_SIGN_ENABLE = True)
            if 'Sign algo' not in req_sections[section]:
               continue
            sign_algo = values.get('Sign algo', None)
            req_sign_algo = "%s,%s:%s" % (uboot_fit_hash_alg, uboot_fit_sign_alg, spl_sign_keyname)
            self.assertEqual(sign_algo, req_sign_algo, 'Signature algorithm for %s not expected value' % section)
            sign_value = values.get('Sign value', None)
            self.assertEqual(len(sign_value), fit_sign_alg_len, 'Signature value for section %s not expected length' % section)

        # The public key added to the SPL DTB tells SPL what has to be signed:
        # "conf" for configuration signatures, "image" for individual image signatures.
        if bb_vars['SPL_DTB_BINARY']:
            dtc_bindir = FitImageTestCase._setup_native('dtc-native')
            spl_dtb_path = os.path.join(bb_vars['DEPLOY_DIR_IMAGE'], bb_vars['SPL_DTB_IMAGE'])
            key_dtb_path = "/signature/key-" + spl_sign_keyname
            req_required = "conf" if bb.utils.to_boolean(bb_vars['SPL_SIGN_CONF'], False) else "image"
            self._verify_dtb_property(dtc_bindir, spl_dtb_path, key_dtb_path, "required", req_required)
            self._verify_dtb_property(dtc_bindir, spl_dtb_path, key_dtb_path, "algo",
                                      "%s,%s" % (uboot_fit_hash_alg, uboot_fit_sign_alg))
            self._verify_dtb_property(dtc_bindir, spl_dtb_path, key_dtb_path, "key-name-hint", spl_sign_keyname)

            # Check the signature of each configuration with the key in the SPL DTB
            if bb.utils.to_boolean(bb_vars['SPL_SIGN_CONF'], False):
                for configuration in UBootFitImageTests._get_uboot_configurations(bb_vars):
                    self._verify_fit_image_signature(uboot_tools_bindir, fitimage_path, spl_dtb_path, configuration)

        # Search for the string passed to mkimage in each signed section of the FIT image.
        # Looks like mkimage supports to add a comment but does not support to read it back.
        a_comment = FitImageTestCase._get_uboot_mkimage_sign_args(bb_vars['SPL_MKIMAGE_SIGN_ARGS'])
        self.logger.debug("a_comment: %s" % a_comment)
        if a_comment:
            found_comments = FitImageTestCase._find_string_in_bin_file(fitimage_path, a_comment)
            self.assertEqual(found_comments, num_signatures, "Expected %d signed and commented (%s) sections in the fitImage." %
                             (num_signatures, a_comment))

    def _check_kernel_dtb(self, bb_vars):
        """
        Check if the device-tree from U-Boot has the kernel public key(s).

        The concat_dtb function of the uboot-sign.bbclass injects the public keys
        which are required for verifying the kernel at run-time into the DTB from
        U-Boot. The following example is from a build with FIT_SIGN_INDIVIDUAL
        set to "1". If it is set to "0" the key-the-kernel-image-key node is not
        present.
        / {
            ...
            signature {
                key-the-kernel-image-key {
                required = "image";
                algo = "sha256,rsa3072";
                ...
            };
            key-the-kernel-config-key {
                required = "conf";
                algo = "sha256,rsa3072";
                ...
            };
        };
        """
        # Setup u-boot-tools-native
        dtc_bindir = FitImageTestCase._setup_native('dtc-native')

        # Check if 1 or 2 signature sections are in the DTB.
        uboot_dtb_path = os.path.join(bb_vars['DEPLOY_DIR_IMAGE'], bb_vars['UBOOT_DTB_IMAGE'])
        algo = "%s,%s" % (bb_vars['FIT_HASH_ALG'], bb_vars['FIT_SIGN_ALG'])
        if bb.utils.to_boolean(bb_vars['FIT_SIGN_INDIVIDUAL']):
            uboot_sign_img_keyname = bb_vars['UBOOT_SIGN_IMG_KEYNAME']
            key_dtb_path = "/signature/key-" + uboot_sign_img_keyname
            self._verify_dtb_property(dtc_bindir, uboot_dtb_path, key_dtb_path, "required", "image")
            self._verify_dtb_property(dtc_bindir, uboot_dtb_path, key_dtb_path, "algo", algo)
            self._verify_dtb_property(dtc_bindir, uboot_dtb_path, key_dtb_path, "key-name-hint", uboot_sign_img_keyname)

        uboot_sign_keyname = bb_vars['UBOOT_SIGN_KEYNAME']
        key_dtb_path = "/signature/key-" + uboot_sign_keyname
        self._verify_dtb_property(dtc_bindir, uboot_dtb_path, key_dtb_path, "required", "conf")
        self._verify_dtb_property(dtc_bindir, uboot_dtb_path, key_dtb_path, "algo", algo)
        self._verify_dtb_property(dtc_bindir, uboot_dtb_path, key_dtb_path, "key-name-hint", uboot_sign_keyname)


    def test_uboot_fit_image(self):
        """
        Summary:     Check if Uboot FIT image and Image Tree Source
                     (its) are built and the Image Tree Source has the
                     correct fields.
        Expected:    1. u-boot-fitImage and u-boot-its can be built
                     2. The type, load address, entrypoint address and
                     default values of U-boot image are correct in the
                     Image Tree Source. Not all the fields are tested,
                     only the key fields that wont vary between
                     different architectures.
                     3. The custom root node (UBOOT_FIT_DESC) and
                     configuration node (UBOOT_FIT_CONF_DESC) descriptions
                     are honoured in the Image Tree Source.
        Product:     oe-core
        Author:      Klaus Heinrich Kiwi <klaus@linux.vnet.ibm.com>
                     based on work by Usama Arif <usama.arif@arm.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# We need at least CONFIG_SPL_LOAD_FIT and CONFIG_SPL_OF_CONTROL set

# Enable creation of the U-Boot fitImage
UBOOT_FITIMAGE_ENABLE = True

# (U-boot) fitImage properties
UBOOT_LOADADDRESS = "0x80080000"
UBOOT_ENTRYPOINT = "0x80080000"
UBOOT_FIT_DESC = "A model description"
UBOOT_FIT_CONF_DESC = "Boot board XYZ config"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "SPL_BINARY"])
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()
        self._test_fitimage(bb_vars)


    def test_sign_standalone_uboot_fit_image(self):
        """
        Summary:     Check if U-Boot FIT image and Image Tree Source (its) are
                     created and signed correctly for the scenario where only
                     the U-Boot proper fitImage is being created and signed.
        Expected:    1) U-Boot its and FIT image are built successfully
                     2) Scanning the its file indicates signing is enabled
                        as requested by SPL_SIGN_ENABLE (using keys generated
                        via UBOOT_FIT_GENERATE_KEYS)
                     3) Dumping the FIT image indicates signature values
                        are present
                     4) Examination of the do_uboot_assemble_fitimage
                     runfile/logfile indicate that UBOOT_MKIMAGE, UBOOT_MKIMAGE_SIGN
                     and SPL_MKIMAGE_SIGN_ARGS are working as expected.
        Product:     oe-core
        Author:      Klaus Heinrich Kiwi <klaus@linux.vnet.ibm.com> based upon
                     work by Paul Eggleton <paul.eggleton@microsoft.com> and
                     Usama Arif <usama.arif@arm.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# There's no U-boot defconfig with CONFIG_FIT_SIGNATURE yet, so we need at
# least CONFIG_SPL_LOAD_FIT and CONFIG_SPL_OF_CONTROL set
# Enable creation and signing of the U-Boot fitImage
UBOOT_FITIMAGE_ENABLE = True
SPL_SIGN_ENABLE = True
SPL_SIGN_KEYNAME = "spl-oe-selftest"
SPL_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
UBOOT_DTB_LOADADDRESS = "0x82000000"
SPL_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
SPL_MKIMAGE_SIGN_ARGS = "-c 'a smart U-Boot comment'"
UBOOT_EXTLINUX = "0"
UBOOT_FIT_GENERATE_KEYS = True
UBOOT_FIT_HASH_ALG = "sha256"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "SPL_BINARY", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        config = self._require_machine_capability(config, machine, '_cap_spl_dtb')
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()
        self._test_fitimage(bb_vars)


    def test_sign_standalone_uboot_fit_image_individual(self):
        """
        Summary:     Check if U-Boot FIT image and Image Tree Source (its) are
                     created and signed correctly when the individual images
                     are signed (SPL_SIGN_INDIVIDUAL = True) instead of the FIT
                     configuration (SPL_SIGN_CONF = False).
        Expected:    1) U-Boot its and FIT image are built successfully
                     2) The its file has a signature node in each image node,
                        no image hash nodes and no configuration signature node
                     3) Dumping the FIT image shows signatures for the images
                        and no signature for the configuration
                     4) The public key in the SPL DTB is required for "image"
                     5) SPL_MKIMAGE_SIGN_ARGS is passed to mkimage
        Product:     oe-core
        """
        machine = self._get_machine_or_skip()
        config = """
# There's no U-boot defconfig with CONFIG_FIT_SIGNATURE yet, so we need at
# least CONFIG_SPL_LOAD_FIT and CONFIG_SPL_OF_CONTROL set
# Enable creation and signing of the individual U-Boot fitImage images
UBOOT_FITIMAGE_ENABLE = True
SPL_SIGN_ENABLE = True
SPL_SIGN_CONF = False
SPL_SIGN_INDIVIDUAL = True
SPL_SIGN_KEYNAME = "spl-individual-oe-selftest"
SPL_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
UBOOT_DTB_LOADADDRESS = "0x82000000"
SPL_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
SPL_MKIMAGE_SIGN_ARGS = "-c 'a smart U-Boot individual comment'"
UBOOT_EXTLINUX = "0"
UBOOT_FIT_GENERATE_KEYS = True
UBOOT_FIT_HASH_ALG = "sha256"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "SPL_BINARY", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        config = self._require_machine_capability(config, machine, '_cap_spl_dtb')
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()
        self._test_fitimage(bb_vars)


    def test_sign_uboot_fit_image_extra_opts(self):
        """
        Summary:     Check if UBOOT_FIT_MKIMAGE_EXTRA_OPTS is passed to
                     mkimage both when creating and when signing the U-Boot
                     fitImage.
        Expected:    1) U-Boot its and FIT image are built and signed
                        successfully
                     2) UBOOT_FIT_MKIMAGE_EXTRA_OPTS = "-E" places the image
                        data after the FIT structure and signing keeps it
                        there: the image nodes have data-offset instead of
                        data
        Product:     oe-core
        Author:      Viswanath Kraleti <viswanath.kraleti@oss.qualcomm.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# Enable creation and signing of the U-Boot fitImage, with external data
UBOOT_FITIMAGE_ENABLE = True
SPL_SIGN_ENABLE = True
SPL_SIGN_KEYNAME = "spl-oe-selftest"
SPL_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
UBOOT_DTB_LOADADDRESS = "0x82000000"
SPL_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
UBOOT_EXTLINUX = "0"
UBOOT_FIT_GENERATE_KEYS = True
UBOOT_FIT_HASH_ALG = "sha256"
UBOOT_FIT_MKIMAGE_EXTRA_OPTS = "-E"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "SPL_BINARY", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        config = self._require_machine_capability(config, machine, '_cap_spl_dtb')
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()
        self._test_fitimage(bb_vars)

        fitimage_path = os.path.join(bb_vars['DEPLOY_DIR_IMAGE'], "u-boot-fitImage-%s" % bb_vars['MACHINE'])
        dtc_bindir = FitImageTestCase._setup_native('dtc-native')
        fdtget_path = os.path.join(dtc_bindir, 'fdtget')
        for node in ('/images/uboot', '/images/fdt'):
            self._verify_dtb_property(dtc_bindir, fitimage_path, node, 'data', None, absent=True)
            result = runCmd('%s %s %s data-offset' % (fdtget_path, fitimage_path, node))
            self.logger.debug("%s data-offset: %s" % (node, result.output))

    UBOOT_FIT_LOADABLES_CONFIG = """
# Two images from UBOOT_FIT_LOADABLES: loadable1 with only the required
# settings, loadable2 with all of them, loaded by the configuration
UBOOT_FIT_LOADABLES = "loadable1 loadable2"
UBOOT_FIT_LOADABLE_FILENAME[loadable1] = "${TOPDIR}/loadable1-dummy.bin"
UBOOT_FIT_LOADABLE_LOADADDRESS[loadable1] = "0x80400000"
UBOOT_FIT_LOADABLE_FILENAME[loadable2] = "${TOPDIR}/loadable2-dummy.bin"
UBOOT_FIT_LOADABLE_LOADADDRESS[loadable2] = "0x80500000"
UBOOT_FIT_LOADABLE_ENTRYPOINT[loadable2] = "0x80500100"
UBOOT_FIT_LOADABLE_TYPE[loadable2] = "standalone"
UBOOT_FIT_LOADABLE_ARCH[loadable2] = "arm"
UBOOT_FIT_LOADABLE_OS[loadable2] = "elf"
UBOOT_FIT_LOADABLE_COMPRESSION[loadable2] = "gzip"
UBOOT_FIT_LOADABLE_DESCRIPTION[loadable2] = "The second loadable"
UBOOT_FIT_CONF_LOADABLES = "loadable2"
"""

    def _fit_get_bb_vars_loadables(self, loadables=['loadable1', 'loadable2']):
        """Get bb_vars including the varflags of UBOOT_FIT_LOADABLES_CONFIG"""
        return self._fit_get_bb_vars(flags={flag: loadables for flag in UBootFitImageTests.UBOOT_FIT_LOADABLE_FLAGS})

    def _check_uboot_loadable_defaults(self, bb_vars):
        """Check that loadable1 of UBOOT_FIT_LOADABLES_CONFIG has no entry and os property"""
        fitimage_path = os.path.join(bb_vars['DEPLOY_DIR_IMAGE'], "u-boot-fitImage-%s" % bb_vars['MACHINE'])
        dtc_bindir = FitImageTestCase._setup_native('dtc-native')
        for prop in ('entry', 'os'):
            self._verify_dtb_property(dtc_bindir, fitimage_path, '/images/loadable1', prop, None, absent=True)

    def test_uboot_fit_image_loadables(self):
        """
        Summary:     Check if the images from UBOOT_FIT_LOADABLES are added
                     to the U-Boot FIT image and Image Tree Source (its).
        Expected:    1) U-Boot its and FIT image are built successfully
                     2) Each UBOOT_FIT_LOADABLES entry has an image node with
                        the properties from its UBOOT_FIT_LOADABLE_* varflags,
                        or their defaults when not set: type "firmware",
                        arch UBOOT_ARCH, compression "none", description
                        "<name> loadable" and no entry or os property
                     3) The configuration loads the images listed in
                        UBOOT_FIT_CONF_LOADABLES after its own ones
                     4) Dumping the FIT image shows the image nodes
        Product:     oe-core
        Author:      Viswanath Kraleti <viswanath.kraleti@oss.qualcomm.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# Enable creation of the U-Boot fitImage
UBOOT_FITIMAGE_ENABLE = True
UBOOT_LOADADDRESS = "0x80080000"
UBOOT_ENTRYPOINT = "0x80080000"
""" + UBootFitImageTests.UBOOT_FIT_LOADABLES_CONFIG
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "SPL_BINARY"])
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars_loadables()
        self._gen_uboot_loadable_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)
        self._check_uboot_loadable_defaults(bb_vars)

    def test_sign_uboot_fit_image_loadables_individual(self):
        """
        Summary:     Check if the images from UBOOT_FIT_LOADABLES are signed
                     like the other images of the U-Boot FIT image when the
                     individual images are signed (SPL_SIGN_INDIVIDUAL = True).
        Expected:    1) U-Boot its and FIT image are built and signed
                        successfully
                     2) The its file has a signature node in each image node,
                        those from UBOOT_FIT_LOADABLES included
                     3) Dumping the FIT image shows signatures for all the
                        images
                     4) SPL_MKIMAGE_SIGN_ARGS is passed to mkimage for each
                        signed image
        Product:     oe-core
        Author:      Viswanath Kraleti <viswanath.kraleti@oss.qualcomm.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# Enable creation and signing of the individual U-Boot fitImage images
UBOOT_FITIMAGE_ENABLE = True
SPL_SIGN_ENABLE = True
SPL_SIGN_CONF = False
SPL_SIGN_INDIVIDUAL = True
SPL_SIGN_KEYNAME = "spl-loadables-oe-selftest"
SPL_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
UBOOT_DTB_LOADADDRESS = "0x82000000"
SPL_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
SPL_MKIMAGE_SIGN_ARGS = "-c 'a smart U-Boot loadables comment'"
UBOOT_EXTLINUX = "0"
UBOOT_FIT_GENERATE_KEYS = True
UBOOT_FIT_HASH_ALG = "sha256"
""" + UBootFitImageTests.UBOOT_FIT_LOADABLES_CONFIG
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "SPL_BINARY", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        config = self._require_machine_capability(config, machine, '_cap_spl_dtb')
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars_loadables()
        self._gen_uboot_loadable_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)
        self._check_uboot_loadable_defaults(bb_vars)

    def test_sign_uboot_fit_image_configurations(self):
        """
        Summary:     Check if the configurations from UBOOT_FIT_CONFIGURATIONS
                     are added to the U-Boot FIT image and Image Tree Source
                     (its) and signed like the default configuration.
        Expected:    1) U-Boot its and FIT image are built and signed
                        successfully
                     2) Each UBOOT_FIT_CONFIGURATIONS entry has a configuration
                        node after the default one, with the firmware,
                        loadables and description from its
                        UBOOT_FIT_CONFIGURATION_* varflags, the description
                        defaulting to the node name, and no fdt property
                     3) Each configuration has a signature node covering its
                        firmware and loadables
                     4) Dumping the FIT image shows signatures for all the
                        configurations, and fit_check_sign verifies each of
                        them with the key in the SPL DTB
                     5) SPL_MKIMAGE_SIGN_ARGS is passed to mkimage for each
                        signed configuration
        Product:     oe-core
        Author:      Viswanath Kraleti <viswanath.kraleti@oss.qualcomm.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# Enable creation and signing of the U-Boot fitImage
UBOOT_FITIMAGE_ENABLE = True
SPL_SIGN_ENABLE = True
SPL_SIGN_KEYNAME = "spl-configurations-oe-selftest"
SPL_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
UBOOT_DTB_LOADADDRESS = "0x82000000"
SPL_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
SPL_MKIMAGE_SIGN_ARGS = "-c 'a smart U-Boot configurations comment'"
UBOOT_EXTLINUX = "0"
UBOOT_FIT_GENERATE_KEYS = True
UBOOT_FIT_HASH_ALG = "sha256"

# Two more configurations: pre-ddr boots loadable1 and loads loadable2,
# minimal only loads U-Boot and has no description set
UBOOT_FIT_CONFIGURATIONS = "pre-ddr minimal"
UBOOT_FIT_CONFIGURATION_FIRMWARE[pre-ddr] = "loadable1"
UBOOT_FIT_CONFIGURATION_LOADABLES[pre-ddr] = "loadable2"
UBOOT_FIT_CONFIGURATION_DESCRIPTION[pre-ddr] = "Boot ahead of the DDR init"
UBOOT_FIT_CONFIGURATION_LOADABLES[minimal] = "uboot"
""" + UBootFitImageTests.UBOOT_FIT_LOADABLES_CONFIG
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "SPL_BINARY", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        config = self._require_machine_capability(config, machine, '_cap_spl_dtb')
        self.write_config(config)
        configurations = ['pre-ddr', 'minimal']
        flags = {flag: ['loadable1', 'loadable2'] for flag in UBootFitImageTests.UBOOT_FIT_LOADABLE_FLAGS}
        flags.update({flag: configurations for flag in UBootFitImageTests.UBOOT_FIT_CONFIGURATION_FLAGS})
        bb_vars = self._fit_get_bb_vars(flags=flags)
        self._gen_uboot_loadable_dummy_images(bb_vars)
        self._test_fitimage(bb_vars)

        # The additional configurations load no device tree
        fitimage_path = os.path.join(bb_vars['DEPLOY_DIR_IMAGE'], "u-boot-fitImage-%s" % bb_vars['MACHINE'])
        dtc_bindir = FitImageTestCase._setup_native('dtc-native')
        for configuration in configurations:
            self._verify_dtb_property(dtc_bindir, fitimage_path, '/configurations/%s' % configuration, 'fdt', None, absent=True)

    def test_sign_cascaded_uboot_fit_image(self):
        """
        Summary:     Check if U-Boot FIT image and Image Tree Source (its) are
                     created and signed correctly for the scenario where both
                     U-Boot proper and Kernel fitImages are being created and
                     signed.
        Expected:    1) U-Boot its and FIT image are built successfully
                     2) Scanning the its file indicates signing is enabled
                        as requested by SPL_SIGN_ENABLE (using keys generated
                        via UBOOT_FIT_GENERATE_KEYS)
                     3) Dumping the FIT image indicates signature values
                        are present
                     4) Examination of the do_uboot_assemble_fitimage that
                     UBOOT_MKIMAGE, UBOOT_MKIMAGE_SIGN and SPL_MKIMAGE_SIGN_ARGS
                     are working as expected.
        Product:     oe-core
        Author:      Klaus Heinrich Kiwi <klaus@linux.vnet.ibm.com> based upon
                     work by Paul Eggleton <paul.eggleton@microsoft.com> and
                     Usama Arif <usama.arif@arm.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# There's no U-boot deconfig with CONFIG_FIT_SIGNATURE yet, so we need at
# least CONFIG_SPL_LOAD_FIT and CONFIG_SPL_OF_CONTROL set
# Enable creation and signing of the U-Boot fitImage
UBOOT_FITIMAGE_ENABLE = True
SPL_SIGN_ENABLE = True
SPL_SIGN_KEYNAME = "spl-cascaded-oe-selftest"
SPL_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
UBOOT_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
UBOOT_MKIMAGE_SIGN_ARGS = "-c 'a smart cascaded U-Boot comment'"
UBOOT_DTB_LOADADDRESS = "0x82000000"
SPL_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
SPL_MKIMAGE_SIGN_ARGS = "-c 'a smart cascaded U-Boot comment'"
UBOOT_EXTLINUX = "0"
UBOOT_FIT_GENERATE_KEYS = True
UBOOT_FIT_HASH_ALG = "sha256"
UBOOT_SIGN_ENABLE = True
UBOOT_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_SIGN_KEYNAME = "cfg-oe-selftest"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "SPL_BINARY", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        config = self._require_machine_capability(config, machine, '_cap_spl_dtb')
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()

        self._gen_signing_key(bb_vars)
        self._test_fitimage(bb_vars)
        self._check_kernel_dtb(bb_vars)

    def test_uboot_atf_tee_fit_image(self):
        """
        Summary:     Check if U-boot FIT image and Image Tree Source
                     (its) are built and the Image Tree Source has the
                     correct fields.
        Expected:    1. Create atf and tee dummy images
                     2. Both u-boot-fitImage and u-boot-its can be built
                     3. The os, load address, entrypoint address and
                        default values of U-boot, ATF and TEE images are
                        correct in the Image Tree Source. Not all the
                        fields are tested, only the key fields that wont
                        vary between different architectures.
                Product:     oe-core
                Author:      Jamin Lin <jamin_lin@aspeedtech.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# We need at least CONFIG_SPL_LOAD_FIT and CONFIG_SPL_OF_CONTROL set

# Enable creation of the U-Boot fitImage
UBOOT_FITIMAGE_ENABLE = True

# (U-boot) fitImage properties
UBOOT_LOADADDRESS = "0x80080000"
UBOOT_ENTRYPOINT = "0x80080000"
UBOOT_FIT_DESC = "A model description"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine)
        config = self._require_machine_capability(config, machine, '_cap_atf_tee')
        self.write_config(config)

        bb_vars = self._fit_get_bb_vars()

        self._gen_atf_tee_dummy_images(bb_vars)

        self._test_fitimage(bb_vars)

    def test_sign_standalone_uboot_atf_tee_fit_image(self):
        """
        Summary:     Check if U-Boot FIT image and Image Tree Source (its) are
                     created and signed correctly for the scenario where only
                     the U-Boot proper fitImage is being created and signed.
        Expected:    1. Create atf and tee dummy images
                     2. U-Boot its and FIT image are built successfully
                     3. Scanning the its file indicates signing is enabled
                        as requested by SPL_SIGN_ENABLE (using keys generated
                        via UBOOT_FIT_GENERATE_KEYS)
                     4. Dumping the FIT image indicates signature values
                        are present
                     5. Examination of the do_uboot_assemble_fitimage
                     runfile/logfile indicate that UBOOT_MKIMAGE, UBOOT_MKIMAGE_SIGN
                     and SPL_MKIMAGE_SIGN_ARGS are working as expected.
                Product:     oe-core
                Author:      Jamin Lin <jamin_lin@aspeedtech.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# There's no U-boot deconfig with CONFIG_FIT_SIGNATURE yet, so we need at
# least CONFIG_SPL_LOAD_FIT and CONFIG_SPL_OF_CONTROL set
# Enable creation and signing of the U-Boot fitImage
UBOOT_FITIMAGE_ENABLE = True
SPL_SIGN_ENABLE = True
SPL_SIGN_KEYNAME = "spl-oe-selftest"
SPL_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_ENTRYPOINT  = "0x80000000"
UBOOT_LOADADDRESS = "0x80000000"
SPL_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
SPL_MKIMAGE_SIGN_ARGS = "-c 'a smart U-Boot ATF TEE comment'"
UBOOT_EXTLINUX = "0"
UBOOT_FIT_GENERATE_KEYS = True
UBOOT_FIT_HASH_ALG = "sha256"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine)
        config = self._require_machine_capability(config, machine, '_cap_spl_dtb')
        config = self._require_machine_capability(config, machine, '_cap_atf_tee')
        self.write_config(config)

        bb_vars = self._fit_get_bb_vars()

        self._gen_atf_tee_dummy_images(bb_vars)

        self._test_fitimage(bb_vars)


    def test_sign_uboot_kernel_individual(self):
        """
        Summary:     Check if the device-tree from U-Boot has two public keys
                     for verifying the kernel FIT image created by the
                     kernel-fit-image.bbclass included.
                     This test sets: FIT_SIGN_INDIVIDUAL = True
        Expected:    There must be two signature nodes. One is required for
                     the individual image nodes, the other is required for the
                     verification of the configuration section.
        """
        machine = self._get_machine_or_skip()
        config = """
# Enable creation of fitImage
UBOOT_SIGN_ENABLE = True
UBOOT_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_SIGN_KEYNAME = "the-kernel-config-key"
UBOOT_SIGN_IMG_KEYNAME = "the-kernel-image-key"
UBOOT_MKIMAGE_DTCOPTS = "-I dts -O dtb -p 2000"
FIT_SIGN_INDIVIDUAL = True
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()
        self._gen_signing_key(bb_vars)

        # Use _bitbake_fit_image so that any board-specific build requirements
        # (e.g. BL31 for sunxi/pine64) are set up before invoking bitbake.
        self._bitbake_fit_image(bb_vars)

        # Just check the DTB of u-boot since there is no u-boot FIT image
        self._check_kernel_dtb(bb_vars)

    def test_sign_uboot_kernel_crt_only(self):
        """
        Summary:     Check if the public keys for verifying the kernel FIT
                     image are added to the U-Boot DTB if only the
                     certificates are available, e.g. because the private
                     keys are in an HSM.
        Expected:    The U-Boot build succeeds without the .key file and
                     the U-Boot DTB has the signature node.
        """
        machine = self._get_machine_or_skip()
        config = """
UBOOT_SIGN_ENABLE = True
UBOOT_SIGN_KEYDIR = "${TOPDIR}/signing-keys-crt-only"
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE", "UBOOT_DTB_BINARY", "UBOOT_ARCH"])
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()
        self._gen_signing_key(bb_vars)
        os.remove(os.path.join(bb_vars['UBOOT_SIGN_KEYDIR'], bb_vars['UBOOT_SIGN_KEYNAME'] + '.key'))

        self._bitbake_fit_image(bb_vars)
        self._check_kernel_dtb(bb_vars)


    def test_sign_uboot_fit_image_without_spl(self):
        """
        Summary:     Check if U-Boot FIT image and Image Tree Source (its) are
                     created and signed correctly for the scenario where only
                     the U-Boot proper fitImage is being created and signed
                     (no SPL included).
        Expected:    1) U-Boot its and FIT image are built successfully
                     2) Scanning the its file indicates signing is enabled
                        as requested by SPL_SIGN_ENABLE (using keys generated
                        via UBOOT_FIT_GENERATE_KEYS)
                     3) Dumping the FIT image indicates signature values
                        are present
                     4) Examination of the do_uboot_assemble_fitimage
                     runfile/logfile indicate that UBOOT_MKIMAGE and
                     UBOOT_MKIMAGE_SIGN are working as expected.
        Product:     oe-core
        Author:      Jamin Lin <jamin_lin@aspeedtech.com>
        """
        machine = self._get_machine_or_skip()
        config = """
# There's no U-boot defconfig with CONFIG_FIT_SIGNATURE yet, so we need at
# least CONFIG_SPL_LOAD_FIT and CONFIG_SPL_OF_CONTROL set
# Enable creation and signing of the U-Boot fitImage (no SPL)
UBOOT_FITIMAGE_ENABLE = True
SPL_DTB_BINARY = ""
SPL_SIGN_ENABLE = True
SPL_SIGN_KEYNAME = "spl-oe-selftest"
SPL_SIGN_KEYDIR = "${TOPDIR}/signing-keys"
UBOOT_FIT_GENERATE_KEYS = True
"""
        config = FitImageTestCase._config_add_machine_settings(config, machine, keys=["UBOOT_MACHINE"])
        self.write_config(config)
        bb_vars = self._fit_get_bb_vars()
        self._test_fitimage(bb_vars)
