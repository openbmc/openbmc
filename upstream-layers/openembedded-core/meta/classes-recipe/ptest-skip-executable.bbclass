#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

# Skip individual ptest executables by replacing them with scripts that
# exit 77, which automake-style and GNOME installed-tests harnesses report
# as SKIP.
#
# This only works for tests that are standalone executable files; it is not
# meant for frameworks where tests are not individual executables. Those
# have their own mechanisms, e.g. RUST_TEST_ARGS = "--skip <name>" with
# ptest-cargo, "runtest --ignore <file>.exp" for DejaGnu, and pytest
# -k/--deselect in run-ptest.
#
# PTEST_SKIP_EXECUTABLE varflags name tests (files or directories) relative
# to PTEST_SKIP_EXECUTABLE_BASEDIR, with the skip reason as value. Empty values
# mean no skip, so ptest_skip_executable_if() can be used to skip a test
# only for a given override:
#
#   inherit ptest-skip-executable
#   PTEST_SKIP_EXECUTABLE_BASEDIR = "${PTEST_PATH}/tests"
#   PTEST_SKIP_EXECUTABLE[foo.test] = "Not reliable under load"
#   PTEST_SKIP_EXECUTABLE[bar.test] = "${@ptest_skip_executable_if('qemuall', 'Too slow under qemu', d)}"
#
# Each entry is either an executable file or a directory; for a directory,
# every executable inside it is skipped. If an entry doesn't exist, isn't
# executable or is a symlink, the build fails. That way, when an upgrade
# renames a test, you find out rather than the old test quietly running
# again.
#
# Exit status 77 is only reported as SKIP if the harness used by run-ptest
# understands it (e.g. the automake test driver or gnome-desktop-testing);
# a run-ptest that treats any non-zero status as failure will report FAIL.
#
# The recipe must also inherit ptest (or a class that does, e.g. ptest-gnome).

PTEST_SKIP_EXECUTABLE_BASEDIR ?= "${PTEST_PATH}"

PACKAGE_PREPROCESS_FUNCS:append = "${@'ptest_skip_executable_apply' if bb.utils.to_boolean(d.getVar('PTEST_ENABLED'), False) else ''}"

def ptest_skip_executable_if(override, reason, d):
    return reason if override in d.getVar('OVERRIDES').split(':') else ''

def ptest_skip_executable_entries(d):
    flags = d.getVarFlags('PTEST_SKIP_EXECUTABLE') or {}
    return [(t, d.getVarFlag('PTEST_SKIP_EXECUTABLE', t)) for t in sorted(flags) if d.getVarFlag('PTEST_SKIP_EXECUTABLE', t)]

def ptest_skip_executable_is_exec(path):
    import stat
    st = os.lstat(path)
    return stat.S_ISREG(st.st_mode) and bool(st.st_mode & 0o111)

# Entries are dynamic varflags, so hash them via PTEST_SKIP_EXECUTABLE_SIGNATURE (set below)
ptest_skip_executable_apply[vardeps] += "PTEST_SKIP_EXECUTABLE_SIGNATURE PTEST_SKIP_EXECUTABLE_BASEDIR"

python ptest_skip_executable_apply() {
    import shlex, stat
    basedir = d.getVar('PTEST_SKIP_EXECUTABLE_BASEDIR')
    base_dir = d.getVar('PKGD') + basedir
    for test, reason in ptest_skip_executable_entries(d):
        path = os.path.join(base_dir, test)
        if os.path.islink(path):
            bb.fatal("PTEST_SKIP_EXECUTABLE: %s in %s is a symlink, name its target instead" % (test, basedir))
        elif os.path.isdir(path):
            files = [os.path.join(root, f) for root, _, names in os.walk(path) for f in names
                     if ptest_skip_executable_is_exec(os.path.join(root, f))]
            if not files:
                bb.fatal("PTEST_SKIP_EXECUTABLE: directory %s in %s contains no executable files" % (test, basedir))
            bb.note("PTEST_SKIP_EXECUTABLE: %s is a directory, skipping all %d executables in it" % (test, len(files)))
        elif os.path.isfile(path):
            if not ptest_skip_executable_is_exec(path):
                bb.fatal("PTEST_SKIP_EXECUTABLE: %s in %s is not executable" % (test, basedir))
            files = [path]
        else:
            bb.fatal("PTEST_SKIP_EXECUTABLE: %s not found in %s" % (test, basedir))
        for file in files:
            name = os.path.relpath(file, base_dir)
            # Replace rather than truncate, so hardlinked copies are left untouched
            mode = stat.S_IMODE(os.lstat(file).st_mode)
            os.unlink(file)
            with open(file, 'w') as f:
                f.write('#!/bin/sh\necho %s >&2\nexit 77\n' % shlex.quote("%s: skipped by PTEST_SKIP_EXECUTABLE: %s" % (name, reason)))
            os.chmod(file, mode)
            bb.note("PTEST_SKIP_EXECUTABLE: skipping %s (%s)" % (name, reason))
}

python () {
    if not bb.data.inherits_class('ptest', d):
        bb.fatal("ptest-skip-executable requires ptest (or a class inheriting it) to be inherited")
    d.setVar('PTEST_SKIP_EXECUTABLE_SIGNATURE', ' '.join('%s=%s' % e for e in ptest_skip_executable_entries(d)))
}
