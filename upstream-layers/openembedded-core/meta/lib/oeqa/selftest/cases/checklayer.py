#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

import os
import re
import tempfile

from oeqa.selftest.case import OESelftestTestCase
from oeqa.utils.commands import runCmd, get_bb_var


class CheckLayerResult:
    def __init__(self, result):
        self.status = result.status
        self.output = result.output
        self.statuses = {}
        self.reports = {}

        # The test name and its status are logged on separate lines, possibly
        # with bitbake output in between, so pair each status with the most
        # recently started test.
        current = None
        for line in self.output.splitlines():
            m = re.search(r'\b(test_\w+) \([\w.]+\)$', line)
            if m:
                current = m.group(1)
                continue
            m = re.search(r'^INFO:\s+\.\.\. (ok|FAIL|ERROR|skipped)\b', line)
            if m and current:
                self.statuses[current] = m.group(1)
                current = None

        # Each failure is reported after all the tests have run, from a
        # "FAIL: test_x (...)" or "ERROR: test_x (...)" line up to the next
        # report, separator or the final count of tests run.
        report = None
        for line in self.output.splitlines():
            m = re.search(r'^INFO: (?:FAIL|ERROR): (test_\w+) \(', line)
            if m:
                report = self.reports.setdefault(m.group(1), [])
                continue
            if re.search(r'^INFO: (?:Ran |={20,}$)', line):
                report = None
            elif report is not None:
                report.append(line)
        self.reports = {test: '\n'.join(lines) for test, lines in self.reports.items()}


class CheckLayerTests(OESelftestTestCase):
    """
    Selftests for yocto-check-layer: Each test creates one or more deliberately
    bad layers and checks that yocto-check-layer reports the problem(s).
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.layerseries = get_bb_var('LAYERSERIES_CORENAMES')

    def setUpLocal(self):
        super().setUpLocal()
        self.layersdir = tempfile.mkdtemp(prefix='checklayer-', dir=self.builddir)
        self.track_for_cleanup(self.layersdir)

        # Give the layers their own git repository so that files at the top
        # of any repository containing the build directory (such as
        # SECURITY.md in oe-core) are not found by test_security.
        runCmd(['git', 'init', '--quiet', self.layersdir])

    def layer_conf(self, layername):
        return ('LAYERNAME = "%s"\n'
                'LAYERSERIES_COMPAT = "%s"\n'
                'LAYERDEPENDS = "oe-core"\n') % (layername, self.layerseries)

    def create_layer(self, name, files):
        """
        Create a layer directory called `name` containing `files` (a dict
        mapping relative paths to the content they will contain).
        """
        path = os.path.join(self.layersdir, name)
        os.makedirs(path)
        for relpath, content in files.items():
            filepath = os.path.join(path, relpath)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'w') as f:
                f.write(content)
        return path

    def run_check_layer(self, layer, args=''):
        """Run yocto-check-layer on `layer`, returning a CheckLayerResult"""
        # The layer goes before additional args, as options like --run-tests take a list
        cmd = 'yocto-check-layer --no-auto %s %s' % (layer, args)
        return CheckLayerResult(runCmd(cmd, ignore_status=True))

    def assertFailedBeforeTests(self, result, *expected):
        """
        Check that yocto-check-layer failed before running any test cases,
        reporting each of the expected strings.
        """
        self.assertNotEqual(result.status, 0, msg=result.output)
        self.assertFalse(result.statuses, msg='Test cases were run:\n%s' % result.output)
        for e in expected:
            self.assertIn(e, result.output)

    def test_empty_directory(self):
        """An empty directory is not detected as a layer at all"""
        layer = self.create_layer('meta-empty-dir', {})
        result = self.run_check_layer(layer)
        self.assertFailedBeforeTests(result)

    def test_missing_layer_conf(self):
        """A layer with a conf directory but no layer.conf is invalid"""
        layer = self.create_layer('meta-no-layer-conf', {'conf/README': ''})
        result = self.run_check_layer(layer)
        self.assertFailedBeforeTests(result)

    def test_layer_conf_parse_error(self):
        """A layer whose layer.conf can't be parsed"""
        layer = self.create_layer('meta-bad-layer-conf', {
            'conf/layer.conf': 'this line is not valid bitbake syntax\n',
        })
        result = self.run_check_layer(layer)
        self.assertFailedBeforeTests(result, os.path.realpath(layer))

    def test_duplicate_layername(self):
        """Two layers with the same LAYERNAME can't be used together"""
        layer_a = self.create_layer('meta-duplicate-a', {
            'conf/layer.conf': self.layer_conf('duplicate'),
        })
        layer_b = self.create_layer('meta-duplicate-b', {
            'conf/layer.conf': self.layer_conf('duplicate'),
        })
        result = self.run_check_layer('%s %s' % (layer_a, layer_b))
        self.assertFailedBeforeTests(result, os.path.realpath(layer_a), os.path.realpath(layer_b))

    def test_duplicate_directory_name(self):
        """Layers with the same directory name each get their own result"""
        invalid = self.create_layer('a/meta-same-name', {'conf/README': ''})
        valid = self.create_layer('b/meta-same-name', {
            'conf/layer.conf': self.layer_conf('same-name'),
        })
        # The valid layer passes as it isn't a distro layer, so all of the
        # distro test cases are skipped. Its results must not shadow the
        # results from the invalid layer.
        result = self.run_check_layer('%s %s' % (invalid, valid), '--run-tests distro')
        self.assertNotEqual(result.status, 0, msg=result.output)
