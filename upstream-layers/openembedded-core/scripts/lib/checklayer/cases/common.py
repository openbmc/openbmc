# Copyright (C) 2017 Intel Corporation
#
# SPDX-License-Identifier: MIT
#

import glob
import os
import unittest
import re
from checklayer import get_signatures, check_command, compare_signatures, get_git_toplevel
from checklayer.case import OECheckLayerTestCase

class CommonCheckLayer(OECheckLayerTestCase):
    @classmethod
    def setUpClass(cls):
        # test_world and test_signatures share one world dump
        cls.world_sigs, _, cls.world_error = get_signatures(cls.td['builddir'])

    def test_readme(self):
        """
        Test that the layer contains a valid README file and that is meets
        the following criteria:
        1. A README file exists in the layer's root directory (case-insensitive)
        2. The README file is not empty
        3. The README contains maintainer information (checks for the word "maintainer")
        4. The README contains patching instructions (checks for the word "patch")
        5. The README contains at least one email address
        If the README references another README file, steps 3, 4, and 5 are skipped.
        """
        if self.tc.layer["layername"] == "oe-core":
            raise unittest.SkipTest("Core layer's README is top level")

        # The top-level README file may have a suffix (like README.rst or README.txt).
        readme_files = glob.glob(os.path.join(self.tc.layer['path'], '[Rr][Ee][Aa][Dd][Mm][Ee]*'))
        self.assertTrue(len(readme_files) > 0,
                        msg="Layer doesn't contain a README file.")

        # There might be more than one file matching the file pattern above
        # (for example, README.rst and README-COPYING.rst). The one with the shortest
        # name is considered the "main" one.
        readme_file = min(readme_files, key=len)
        data = ''
        with open(readme_file, 'r') as f:
            data = f.read()
        self.assertTrue(data,
                msg="Layer contains a README file but it is empty.")

        # If a layer's README references another README, then the checks below are not valid
        if re.search('README', data, re.IGNORECASE):
            print("Layer README references another README; skipping further README checks.")
            return

        if 'maintainer' not in data.lower():
            self.fail("No maintainer info found in %s." % readme_file)
        if 'patch' not in data.lower():
            self.fail("No patching info found in %s." % readme_file)
        # Check that there is an email address in the README
        email_regex = re.compile(r"[^@]+@[^@]+")
        if not email_regex.search(data):
            self.fail("No email address found in %s." % readme_file)

    def find_file_by_name(self, globs):
        """
        Utility function to find a file that matches the specified list of
        globs, in either the layer directory itself or the repository top-level
        directory.
        """
        directories = [self.tc.layer["path"]]
        toplevel = get_git_toplevel(directories[0])
        if toplevel:
            directories.append(toplevel)

        for path in directories:
            for name in globs:
                files = glob.glob(os.path.join(path, name))
                if files:
                    return sorted(files)[0]
        return None

    def test_security(self):
        """
        Test that the layer has a SECURITY.md (or similar) file, either in the
        layer itself or at the top of the containing git repository.
        """
        if self.tc.layer["layername"] == "oe-core":
            raise unittest.SkipTest("Core layer's SECURITY is top level")

        filename = self.find_file_by_name(("SECURITY", "SECURITY.*"))
        self.assertTrue(filename, msg="Layer doesn't contain a SECURITY.md file.")

        size = os.path.getsize(filename)
        self.assertGreater(size, 0, msg=f"{filename} has no content.")

    def test_parse(self):
        check_command('Layer %s failed to parse.' % self.tc.layer['name'],
                      'bitbake -p')

    def test_show_environment(self):
        check_command('Layer %s failed to show environment.' % self.tc.layer['name'],
                      'bitbake -e')

    def test_world(self):
        '''
        "bitbake world" is expected to work. test_signatures does not cover that
        because it is more lenient and ignores recipes in a world build that
        are not actually buildable, so here we fail when "bitbake -S none world"
        fails.
        '''
        if self.world_error:
            raise RuntimeError(self.world_error)

    def test_world_inherit_class(self):
        '''
        This also does "bitbake -S none world" along with inheriting "yocto-check-layer"
        class, which can do additional per-recipe test cases.
        '''
        msg = []
        _, _, error = get_signatures(self.td['builddir'], machine=None, extravars='BB_ENV_PASSTHROUGH_ADDITIONS="$BB_ENV_PASSTHROUGH_ADDITIONS INHERIT" INHERIT="yocto-check-layer"')
        if error:
            msg.append(error)
        if msg:
            msg.insert(0, 'Layer %s failed additional checks from yocto-check-layer.bbclass\nSee below log for specific recipe parsing errors:\n' % \
                self.tc.layer['name'])
            self.fail('\n'.join(msg))

    def test_patches_upstream_status(self):
        import sys
        sys.path.append(os.path.join(sys.path[0], '../../../../meta/lib/'))
        import oe.qa
        patches = []
        for dirpath, dirs, files in os.walk(self.tc.layer['path']):
            for filename in files:
                if filename.endswith(".patch"):
                    ppath = os.path.join(dirpath, filename)
                    if oe.qa.check_upstream_status(ppath):
                        patches.append(ppath)
        self.assertEqual(len(patches), 0 , \
                msg="Found following patches with malformed or missing upstream status:\n%s" % '\n'.join([str(patch) for patch in patches]))

    def test_signatures(self):
        if self.world_sigs is None:
            raise RuntimeError(self.world_error)
        msg = compare_signatures(self.td['sigs'], self.world_sigs)
        if msg is not None:
            self.fail('Adding layer %s changed signatures.\n%s' % (self.tc.layer['name'], msg))

    def test_layername(self):
        self.assertTrue(self.tc.layer['has_layername'], "Layer %s does not set LAYERNAME in conf/layer.conf." \
             % self.tc.layer['name'])

    def test_layerseries_compat(self):
        self.assertTrue(self.tc.layer['compat'], "Layer %s (%s) does not set compatible oe-core versions via LAYERSERIES_COMPAT." \
             % (self.tc.layer['layername'], self.tc.layer['name']))

    def test_not_bsp_and_distro(self):
        if (self.tc.layer["is_bsp"] and self.tc.layer["is_distro"]) \
                and not self.tc.layer["layername"] == "oe-core":
            self.fail("Layer %s is both a BSP and a DISTRO layer, this is not valid." % self.tc.layer["name"])
