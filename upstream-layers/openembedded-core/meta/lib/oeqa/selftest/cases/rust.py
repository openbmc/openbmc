# SPDX-License-Identifier: MIT
import os
import subprocess
import time
from oeqa.core.decorator import OETestTag
from oeqa.core.decorator.data import skipIfArch
from oeqa.core.case import OEPTestResultTestCase
from oeqa.selftest.case import OESelftestTestCase
from oeqa.utils.commands import runCmd, bitbake, get_bb_var, runqemu
from oeqa.utils.sshcontrol import SSHControl

def parse_results(filename):
    tests = {}
    with open(filename, "r") as f:
        lines = f.readlines()
        for line in lines:
            if "..." in line and "test [" in line:
                test = line.split("test ")[1].split(" ... ")[0]
                if "] " in test:
                    test = test.split("] ", 1)[1]
                result = line.split(" ... ")[1].strip()
                if result == "ok":
                    result = "PASS"
                elif result == "failed":
                    result = "FAIL"
                elif "ignored" in result:
                    result = "SKIPPED"
                if test in tests:
                    if tests[test] != result:
                        print("Duplicate and mismatching result %s for %s" % (result, test))
                    else:
                        print("Duplicate result %s for %s" % (result, test))
                else:
                    tests[test] = result
    return tests

# Total time taken for testing is of about 2hr 20min, with PARALLEL_MAKE set to 40 number of jobs.
@OETestTag("toolchain-system")
@OETestTag("toolchain-user")
@OETestTag("runqemu")
class RustSelfTestSystemEmulated(OESelftestTestCase, OEPTestResultTestCase):

    @skipIfArch(['mips', 'mips64'])
    def test_rust(self, *args, **kwargs):
        # build remote-test-server before image build
        recipe = "rust"
        start_time = time.time()
        bitbake("{} -c test_compile".format(recipe))
        builddir = get_bb_var("B", "rust")
        sourcedir = get_bb_var("RUSTSRC", "rust")
        # build core-image-minimal with required packages
        default_installed_packages = ["libgcc", "libstdc++", "libatomic", "libgomp", "libzstd", "llvm", "openssl"]
        features = []
        features.append('IMAGE_FEATURES += "ssh-server-dropbear"')
        features.append('CORE_IMAGE_EXTRA_INSTALL += "{0}"'.format(" ".join(default_installed_packages)))
        self.write_config("\n".join(features))
        bitbake("core-image-minimal")

        # Exclude the test folders that error out while building
        # TODO: Fix the errors and include them for testing
        # no-fail-fast: Run all tests regardless of failure.
        # bless: First runs rustfmt to format the codebase,
        # then runs tidy checks.
        exclude_list =  [
                            'src/bootstrap',
                            'src/doc/rustc',
                            'src/doc/rustdoc',
                            'src/doc/unstable-book',
                            'src/etc/test-float-parse',
                            'src/librustdoc',
                            'src/rustdoc-json-types',
                            'src/tools/coverage-dump',
                            'src/tools/jsondoclint',
                            'src/tools/lint-docs',
                            'src/tools/remote-test-client',
                            'src/tools/replace-version-placeholder',
                            'src/tools/rust-analyzer',
                            'src/tools/rustdoc-themes',
                            'src/tools/rust-installer',
                            'src/tools/test-float-parse',
                            'src/tools/tier-check',
                            'src/tools/suggest-tests',
                            'src/tools/tidy',
                            'tests/assembly-llvm/asm/aarch64-outline-atomics.rs',
                            'tests/assembly-llvm/c-variadic/arm.rs',
                            'tests/assembly-llvm/x86_64-windows-float-abi.rs',
                            'tests/codegen-llvm/thread-local.rs',
                            'tests/mir-opt/',
                            'tests/run-make',
                            'tests/run-make-fulldeps',
                            'tests/rustdoc',
                            'tests/rustdoc-json',
                            'tests/rustdoc-js-std',
                            'tests/ui/abi/stack-probes-lto.rs',
                            'tests/ui/abi/stack-probes.rs',
                            'tests/ui/asm/arm-high-dregs.rs#baseline',
                            'tests/ui/codegen/huge-stacks.rs',
                            'tests/ui/codegen/mismatched-data-layouts.rs',
                            'tests/codegen-llvm/rust-abi-arch-specific-adjustment.rs',
                            'tests/ui/debuginfo/debuginfo-emit-llvm-ir-and-split-debuginfo.rs',
                            'tests/ui/feature-gates/version_check.rs',
                            'tests/ui-fulldeps/',
                            'tests/ui/process/nofile-limit.rs',
                            'tidyselftest'
                        ]

        exclude_fail_tests = " ".join([" --exclude " + item for item in exclude_list])
        # Add exclude_fail_tests with other test arguments
        testargs =  exclude_fail_tests + " --no-doc --no-fail-fast --bless --skip src/librustdoc --skip src/tools/rustdoc"

        # wrap the execution with a qemu instance.
        # Set QEMU RAM to 1024MB to support running unit tests for the compiler crate, including larger
        # test cases and parallel execution in the test environment.
        with runqemu("core-image-minimal", runqemuparams = "nographic", qemuparams = "-m 1024") as qemu:
            # Copy remote-test-server to image through scp
            host_sys = get_bb_var("RUST_BUILD_SYS", "rust")
            ssh = SSHControl(ip=qemu.ip, logfile=qemu.sshlog, user="root")
            ssh.copy_to(builddir + "/rust-build/" + host_sys + "/stage2-tools-bin/remote-test-server","~/")
            # Execute remote-test-server on image through background ssh
            command = '~/remote-test-server --bind 0.0.0.0:12345 -v'
            sshrun=subprocess.Popen(("ssh", '-o',  'UserKnownHostsFile=/dev/null', '-o',  'StrictHostKeyChecking=no', '-f', "root@%s" % qemu.ip, command), shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            # Get the values of variables.
            tcpath = get_bb_var("TARGET_SYS", "rust")
            targetsys = get_bb_var("RUST_TARGET_SYS", "rust")
            rustlibpath = get_bb_var("WORKDIR", "rust")
            tmpdir = get_bb_var("TMPDIR", "rust")
            staging_dir_native = get_bb_var("STAGING_DIR_NATIVE", "core-image-minimal")

            # Set path for target-poky-linux-gcc, RUST_TARGET_PATH and hosttools.
            cmd = "export TARGET_VENDOR=\"-poky\";"
            cmd = cmd + " export OPENSSL_DIR=%s/usr;" %(staging_dir_native)
            cmd = cmd + " export PATH=%s/recipe-sysroot-native/usr/bin/python3-native:%s/recipe-sysroot-native/usr/bin:%s/recipe-sysroot-native/usr/bin/%s:%s/hosttools:$PATH;" % (rustlibpath, rustlibpath, rustlibpath, tcpath, tmpdir)
            cmd = cmd + " export RUST_TARGET_PATH=%s/rust-targets;" % rustlibpath
            # Strip debug symbols from test binaries to reduce size (300+ MB -> ~140 MB)
            # PowerPC mac99 QEMU has 768MB RAM limit, so we need to minimize test binary sizes
            cmd = cmd + " export RUSTFLAGS='-C strip=debuginfo -Clink-arg=-lz -Clink-arg=-lzstd';"
            # Trigger testing.
            # Run bootstrap from sourcedir with explicit --build-dir and --config
            # pointing to the separate build directory.
            cmd = cmd + " export TEST_DEVICE_ADDR=\"%s:12345\";" % qemu.ip
            cmd = cmd + " cd %s; python3 src/bootstrap/bootstrap.py --build-dir %s/rust-build --config %s/config.toml test %s --target %s" % (sourcedir, builddir, builddir, testargs, targetsys)
            retval = runCmd(cmd)
            end_time = time.time()

            resultlog = rustlibpath + "/results-log.txt"
            with open(resultlog, "w") as f:
                f.write(retval.output)

            ptestsuite = "rust"
            self.ptest_section(ptestsuite, duration = int(end_time - start_time), logfile=resultlog)
            test_results = parse_results(resultlog)
            for test in test_results:
                self.ptest_result(ptestsuite, test, test_results[test])

# Regression test for bug 16076 - verify static linking with TCLIBC=musl
class RustStaticMuslTest(OESelftestTestCase):

    RECIPE = "rust-static-musl-test"

    def setUp(self):
        super().setUp()
        self.write_config(
            'TCLIBC = "musl"\n'
            'RUSTFLAGS:append:pn-%s = " -C target-feature=+crt-static"\n' % self.RECIPE
        )
        result = bitbake(self.RECIPE, ignore_status=True)
        self.assertEqual(result.status, 0,
            msg="bitbake %s failed:\n%s" % (self.RECIPE, result.output))

    def test_static_musl_linking(self):
        workdir = get_bb_var("WORKDIR", self.RECIPE)
        cargo_target_subdir = get_bb_var("CARGO_TARGET_SUBDIR", self.RECIPE)
        pn = get_bb_var("PN", self.RECIPE)
        binary = os.path.join(workdir, "build", "target",
                              cargo_target_subdir, pn)

        # Check the ELF headers directly to support:
        # - "statically linked" and
        # - "static-pie linked"
        result = runCmd("readelf --program-headers --dynamic --wide %s" % binary)
        self.assertNotIn("INTERP", result.output,
            msg="Binary has a program interpreter. Regression of bug 16076.\n"
                "readelf output: %s" % result.output)
        self.assertNotIn("(NEEDED)", result.output,
            msg="Binary needs shared libraries. Regression of bug 16076.\n"
                "readelf output: %s" % result.output)
