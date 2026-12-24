# Based on runqemu.py test file
#
# Copyright (c) 2017 Wind River Systems, Inc.
#
# SPDX-License-Identifier: MIT
#

import hashlib
import json
import os
import subprocess
import uuid

from oeqa.selftest.case import OESelftestTestCase
from oeqa.utils.commands import bitbake, runqemu, get_bb_var, get_bb_vars, runCmd
from oeqa.core.decorator.data import skipIfNotArch
from oeqa.core.decorator import OETestTag
import oe.qemu

class UkiTest(OESelftestTestCase):
    """Boot Unified Kernel Image (UKI) generated with uki.bbclass on UEFI firmware (omvf/edk2)"""

    @skipIfNotArch(['i586', 'i686', 'x86_64'])
    @OETestTag("runqemu")
    def test_uki_boot_systemd(self):
        """Build and boot into UEFI firmware (omvf/edk2), systemd-boot, initrd without systemd, rootfs with systemd"""
        image = "core-image-minimal"
        runqemu_params = get_bb_var('TEST_RUNQEMUPARAMS', image) or ""
        cmd = "runqemu %s nographic serial wic ovmf" % (runqemu_params)
        if oe.qemu.qemu_use_kvm(self.td.get('QEMU_USE_KVM', 0), self.td["TARGET_ARCH"]):
            cmd += " kvm"

        self.write_config("""
# efi firmware must load systemd-boot, not grub
EFI_PROVIDER = "systemd-boot"

# image format must be wic, needs esp partition for firmware etc
IMAGE_FSTYPES:pn-%s:append = " wic"
WKS_FILE = "efi-uki-bootdisk.wks.in"

# efi, uki and systemd features must be enabled
INIT_MANAGER = "systemd"
MACHINE_FEATURES:append = " efi"
IMAGE_CLASSES:append:pn-core-image-minimal = " uki"

# uki embeds also an initrd
INITRAMFS_IMAGE = "core-image-minimal-initramfs"

# runqemu must not load kernel separately, it's in the uki
QB_KERNEL_ROOT = ""
QB_DEFAULT_KERNEL = "none"

# boot command line provided via uki, not via bootloader
UKI_CMDLINE = "rootwait root=LABEL=root console=${KERNEL_CONSOLE}"

# disable kvm, breaks boot
QEMU_USE_KVM = False

IMAGE_CLASSES:remove = 'testimage'
""" % (image))

        uki_filename = get_bb_var('UKI_FILENAME', image)

        bitbake(image + " ovmf")
        with runqemu(image, ssh=False, launch_cmd=cmd) as qemu:
            self.assertTrue(qemu.runner.logged, "Failed: %s" % cmd)

            # Verify from efivars that firmware was:
            # x86_64, qemux86_64, ovmf = edk2
            cmd = "echo $( cat /sys/firmware/efi/efivars/LoaderFirmwareInfo-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f ) | grep 'EDK II'"
            status, output = qemu.run_serial(cmd)
            self.assertEqual(1, status, 'Failed to run command "%s": %s' % (cmd, output))

            # Check that systemd-boot was the loader
            cmd = "echo $( cat /sys/firmware/efi/efivars/LoaderInfo-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f ) | grep systemd-boot"
            status, output = qemu.run_serial(cmd)
            self.assertEqual(1, status, 'Failed to run command "%s": %s' % (cmd, output))

            # Check that systemd-stub was used
            cmd = "echo $( cat /sys/firmware/efi/efivars/StubInfo-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f ) | grep systemd-stub"
            status, output = qemu.run_serial(cmd)
            self.assertEqual(1, status, 'Failed to run command "%s": %s' % (cmd, output))

            # Check that the compiled uki file was booted into
            cmd = "echo $( cat /sys/firmware/efi/efivars/LoaderEntrySelected-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f ) | grep '%s'" % (uki_filename)
            status, output = qemu.run_serial(cmd)
            self.assertEqual(1, status, 'Failed to run command "%s": %s' % (cmd, output))

    @skipIfNotArch(['i586', 'i686', 'x86_64'])
    @OETestTag("runqemu")
    def test_uki_sysvinit(self):
        """Build and boot into UEFI firmware (omvf/edk2), systemd-boot, initrd with sysvinit, rootfs with sysvinit"""
        config = """
# efi firmware must load systemd-boot, not grub
EFI_PROVIDER = "systemd-boot"

# image format must be wic, needs esp partition for firmware etc
IMAGE_FSTYPES:pn-core-image-base:append = " wic"
WKS_FILE = "efi-uki-bootdisk.wks.in"

# efi, uki and systemd features must be enabled
MACHINE_FEATURES:append = " efi"
IMAGE_CLASSES:append:pn-core-image-base = " uki"

# uki embeds also an initrd, no systemd or udev
INITRAMFS_IMAGE = "core-image-initramfs-boot"

# runqemu must not load kernel separately, it's in the uki
QB_KERNEL_ROOT = ""
QB_DEFAULT_KERNEL = "none"

# boot command line provided via uki, not via bootloader
UKI_CMDLINE = "rootwait root=LABEL=root console=${KERNEL_CONSOLE}"

# qemu provides the devicetree at boot, do not embed a dtb in the uki for selftests
UKI_DEVICETREE = ""

# disable kvm, breaks boot
QEMU_USE_KVM = False

IMAGE_CLASSES:remove = 'testimage'
"""
        self.append_config(config)
        bitbake('core-image-base ovmf')
        runqemu_params = get_bb_var('TEST_RUNQEMUPARAMS', 'core-image-base') or ""
        uki_filename = get_bb_var('UKI_FILENAME', 'core-image-base')
        self.remove_config(config)

        with runqemu('core-image-base', ssh=False,
                     runqemuparams='%s slirp nographic ovmf' % (runqemu_params), image_fstype='wic') as qemu:
            # Verify from efivars that firmware was:
            # x86_64, qemux86_64, ovmf = edk2
            cmd = "echo $( cat /sys/firmware/efi/efivars/LoaderFirmwareInfo-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f ) | grep 'EDK II'"
            status, output = qemu.run_serial(cmd)
            self.assertEqual(1, status, 'Failed to run command "%s": %s' % (cmd, output))

            # Check that systemd-boot was the loader
            cmd = "echo $( cat /sys/firmware/efi/efivars/LoaderInfo-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f ) | grep systemd-boot"
            status, output = qemu.run_serial(cmd)
            self.assertEqual(1, status, 'Failed to run command "%s": %s' % (cmd, output))

            # Check that systemd-stub was used
            cmd = "echo $( cat /sys/firmware/efi/efivars/StubInfo-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f ) | grep systemd-stub"
            status, output = qemu.run_serial(cmd)
            self.assertEqual(1, status, 'Failed to run command "%s": %s' % (cmd, output))

            # Check that the compiled uki file was booted into
            cmd = "echo $( cat /sys/firmware/efi/efivars/LoaderEntrySelected-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f ) | grep '%s'" % (uki_filename)
            status, output = qemu.run_serial(cmd)
            self.assertEqual(1, status, 'Failed to run command "%s": %s' % (cmd, output))

class UkiContentTest(OESelftestTestCase):
    """Check what uki.bbclass puts in the UKI, without booting it"""

    def setUpLocal(self):
        super().setUpLocal()
        self.fixtures = os.path.join(self.builddir, 'uki-selftest')
        self.track_for_cleanup(self.fixtures)

    def uki_config(self, name, config=""):
        return """
EFI_PROVIDER = "systemd-boot"
MACHINE_FEATURES:append = " efi"
IMAGE_CLASSES:append:pn-core-image-minimal = " uki"
INITRAMFS_IMAGE:pn-core-image-minimal = "core-image-initramfs-boot"
# one file per build: do_uki writes to the deploy directory and only reruns
# when its variables change
UKI_FILENAME = "uki-selftest-%s.efi"
""" % name + config

    def build_uki(self, name, config="", inspect_args=()):
        """Build the UKI with config and return its sections and the image variables"""
        self.write_config(self.uki_config(name, config))
        bitbake('core-image-minimal -c uki')
        bb_vars = get_bb_vars(['DEPLOY_DIR_IMAGE', 'INITRAMFS_FSTYPES', 'MACHINE',
                               'STAGING_BINDIR_NATIVE', 'UKI_CMDLINE', 'UKI_FILENAME',
                               'UKI_KERNEL_FILENAME', 'UKI_OS_RELEASE'], 'core-image-minimal')
        uki = os.path.join(bb_vars['DEPLOY_DIR_IMAGE'], bb_vars['UKI_FILENAME'])
        bindir = bb_vars['STAGING_BINDIR_NATIVE']
        # ukify needs pefile, from the native python
        result = runCmd([os.path.join(bindir, 'nativepython3'), os.path.join(bindir, 'ukify'),
                         'inspect', uki, '--all', '--json=short', *inspect_args],
                        stderr=subprocess.PIPE)
        return json.loads(result.output), bb_vars

    def fixture(self, name, content):
        """Write a test input file in the build directory"""
        path = os.path.join(self.fixtures, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write(content)
        return path

    def devicetree_fixtures(self):
        """Write two devicetrees and an overlay in the deploy directory, where uki.bbclass looks for them"""
        deploy_dir = get_bb_var('DEPLOY_DIR_IMAGE')
        os.makedirs(deploy_dir, exist_ok=True)
        paths = []
        for name in ('uki-selftest-a.dtb', 'uki-selftest-b.dtb', 'uki-selftest-c.dtbo'):
            path = os.path.join(deploy_dir, name)
            with open(path, 'w') as f:
                f.write('%s placeholder\n' % name)
            self.track_for_cleanup(path)
            paths.append(path)
        return paths

    def hwids_fixture(self):
        """Write a directory for UKI_HWIDS and return it with the device it describes"""
        device = {
            'type': 'devicetree',
            'name': 'UKI selftest board',
            'compatible': 'oe,uki-selftest',
            'hwids': ['5ef2d13c-6c84-4a91-9a8e-3a3c6e5d1f20'],
        }
        self.fixture('hwids/board.json', json.dumps(device))
        return os.path.join(self.fixtures, 'hwids'), device

    @staticmethod
    def sha256(path):
        with open(path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_sections(self):
        """The UKI holds the kernel, initramfs, command line and os-release of the build"""
        sections, bb_vars = self.build_uki('sections')
        deploy_dir = bb_vars['DEPLOY_DIR_IMAGE']
        kernel = os.path.join(deploy_dir, bb_vars['UKI_KERNEL_FILENAME'])
        initramfs = os.path.join(deploy_dir, 'core-image-initramfs-boot-%s.%s'
                                 % (bb_vars['MACHINE'], bb_vars['INITRAMFS_FSTYPES'].split()[0]))
        # ukify embeds a PE kernel as is, but decompresses a compressed one that is not
        self.assertEqual(sections['.linux']['sha256'], self.sha256(kernel))
        self.assertEqual(sections['.initrd']['sha256'], self.sha256(initramfs))
        self.assertEqual(sections['.cmdline']['text'], bb_vars['UKI_CMDLINE'])
        with open(bb_vars['UKI_OS_RELEASE']) as f:
            self.assertEqual(sections['.osrel']['text'], f.read())

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_os_release(self):
        """UKI_OS_RELEASE replaces the os-release embedded in the UKI"""
        content = 'ID=uki-selftest\nNAME="UKI selftest"\n'
        os_release = self.fixture('os-release', content)
        sections, _ = self.build_uki('os-release', 'UKI_OS_RELEASE = "%s"\n' % os_release)
        self.assertEqual(sections['.osrel']['text'], content)

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_devicetree(self):
        """A single devicetree is embedded as .dtb and several as .dtbauto, overlays are left out"""
        dtb_a, dtb_b, _ = self.devicetree_fixtures()

        # devicetrees are looked up by their base name
        sections, _ = self.build_uki('devicetree',
                                     'UKI_DEVICETREE = "vendor/uki-selftest-a.dtb vendor/uki-selftest-c.dtbo"\n')
        self.assertEqual(sections['.dtb']['sha256'], self.sha256(dtb_a))
        self.assertNotIn('.dtbauto', sections)

        # UKI_DEVICETREE defaults to KERNEL_DEVICETREE, which can list overlays
        sections, _ = self.build_uki('devicetree-auto',
                                     'KERNEL_DEVICETREE:pn-core-image-minimal = "vendor/uki-selftest-a.dtb '
                                     'vendor/uki-selftest-b.dtb vendor/uki-selftest-c.dtbo"\n')
        self.assertEqual([dtb['sha256'] for dtb in sections.get('.dtbauto', [])],
                         [self.sha256(dtb_a), self.sha256(dtb_b)])
        self.assertNotIn('.dtb', sections)

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_hwids(self):
        """UKI_HWIDS adds the hardware IDs of its directory to the UKI"""
        hwids_dir, device = self.hwids_fixture()
        dump = os.path.join(self.fixtures, 'hwids.bin')
        sections, _ = self.build_uki('hwids', 'UKI_HWIDS = "%s"\n' % hwids_dir,
                                     ['--section', '.hwids:binary@%s' % dump])
        self.assertIn('.hwids', sections)
        with open(dump, 'rb') as f:
            hwids = f.read()
        self.assertIn(uuid.UUID(device['hwids'][0]).bytes_le, hwids)
        self.assertIn(device['name'].encode() + b'\0', hwids)
        self.assertIn(device['compatible'].encode() + b'\0', hwids)

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_without_initramfs_and_cmdline(self):
        """The initramfs and the command line are optional"""
        sections, _ = self.build_uki('minimal',
                                     'INITRAMFS_IMAGE:pn-core-image-minimal = ""\n'
                                     'UKI_CMDLINE = ""\n')
        self.assertNotIn('.initrd', sections)
        self.assertNotIn('.cmdline', sections)

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_initramfs_fstypes(self):
        """With several INITRAMFS_FSTYPES, the UKI holds the first one"""
        fstypes = 'INITRAMFS_FSTYPES:pn-%s = "cpio.xz cpio.gz"\n'
        sections, bb_vars = self.build_uki('initramfs-fstypes',
                                           fstypes % 'core-image-minimal' +
                                           fstypes % 'core-image-initramfs-boot')
        initramfs = os.path.join(bb_vars['DEPLOY_DIR_IMAGE'],
                                 'core-image-initramfs-boot-%s.cpio.xz' % bb_vars['MACHINE'])
        self.assertEqual(sections['.initrd']['sha256'], self.sha256(initramfs))

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_kernel_version(self):
        """KERNEL_VERSION sets the kernel release of the UKI"""
        sections, _ = self.build_uki('kernel-version',
                                     'KERNEL_VERSION:pn-core-image-minimal = "0.0.0-uki-selftest"\n')
        self.assertEqual(sections['.uname']['text'], '0.0.0-uki-selftest')

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_ukify_config(self):
        """UKI_CONFIG_FILE settings apply where uki.bbclass passes no such option, UKIFY_CMD can add options"""
        dtb_a, dtb_b, _ = self.devicetree_fixtures()
        fallback_dtb = self.fixture('fallback.dtb', 'fallback devicetree placeholder\n')
        hwids_dir, _ = self.hwids_fixture()
        config = self.fixture('uki.conf', '[UKI]\nCmdline=uki-selftest\nDeviceTree=%s\nHWIDs=%s\n'
                              % (fallback_dtb, hwids_dir))
        sections, _ = self.build_uki('ukify-config',
                                     'UKI_CONFIG_FILE = "%s"\n' % config +
                                     'UKI_CMDLINE = ""\n'
                                     'UKI_DEVICETREE = "uki-selftest-a.dtb uki-selftest-b.dtb"\n'
                                     'UKIFY_CMD = "ukify build --section=.oetest:uki-selftest"\n')
        self.assertEqual(sections['.cmdline']['text'], 'uki-selftest')
        # with several devicetrees, the one of the configuration is the fallback
        self.assertEqual(sections['.dtb']['sha256'], self.sha256(fallback_dtb))
        self.assertEqual([dtb['sha256'] for dtb in sections.get('.dtbauto', [])],
                         [self.sha256(dtb_a), self.sha256(dtb_b)])
        # HWIDs= does not apply: uki.bbclass always passes UKI_HWIDS, empty here
        self.assertNotIn('.hwids', sections)
        self.assertEqual(sections['.oetest']['sha256'], hashlib.sha256(b'uki-selftest').hexdigest())

    @skipIfNotArch(['x86_64', 'aarch64'])
    def test_uki_missing_inputs(self):
        """A missing input fails do_uki with an error that names it"""
        cases = [
            ('UKI_OS_RELEASE = "/nonexistent/os-release"', r'cannot find os-release /nonexistent/os-release'),
            ('UKI_HWIDS = "/nonexistent/hwids"', r'cannot find UKI_HWIDS directory /nonexistent/hwids'),
            ('UKI_DEVICETREE = "uki-selftest-missing.dtb"', r'cannot find \S+/uki-selftest-missing\.dtb'),
            ('UKI_KERNEL_FILENAME = "uki-selftest-missing-kernel"', r'cannot find \S+/uki-selftest-missing-kernel'),
            ('UKI_KERNEL_FILENAME = ""', r'UKI_KERNEL_FILENAME not set'),
        ]
        for config, error in cases:
            with self.subTest(config=config):
                self.write_config(self.uki_config('missing', config + '\n'))
                result = bitbake('core-image-minimal -c uki', ignore_status=True)
                self.assertNotEqual(result.status, 0, result.output)
                self.assertRegex(result.output, error)
