#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

import json
import os
import tempfile
from unittest.case import TestCase

import bb.data
import oe.data

class TestExport2Json(TestCase):
    # Test boolean values work in exported json data
    def test_boolean_values(self):
        d = bb.data.init()
        d.setVar("STRVAR", "/some/path")
        d.setVar("TRUEVAR", True)
        d.setVar("FALSEVAR", False)
        with tempfile.TemporaryDirectory() as tmpdir:
            jsonfile = os.path.join(tmpdir, "data.json")
            oe.data.export2json(d, jsonfile, searchString="/some", replaceString="/other")
            with open(jsonfile) as f:
                data = json.load(f)
        self.assertEqual(data["STRVAR"], "/other/path")
        self.assertIs(data["TRUEVAR"], True)
        self.assertIs(data["FALSEVAR"], False)
