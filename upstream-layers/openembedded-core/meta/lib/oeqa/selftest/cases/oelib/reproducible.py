#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

import os
import tempfile
import unittest
from pathlib import Path

import bb.data
import oe.reproducible


class TestYoungestFileGitMetadata(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory(
            prefix="oe-reproducible-git-")
        self.addCleanup(temporary_directory.cleanup)
        self.source = Path(temporary_directory.name, "source")
        self.source.mkdir()
        self.d = bb.data.init()
        self.d.setVar("UNPACKDIR",
                      str(Path(temporary_directory.name, "unpack")))
        self.write("source.c", 1000000000)

    def write(self, name, epoch):
        path = self.source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture\n")
        os.utime(path, (epoch, epoch))
        return path

    def youngest(self):
        return oe.reproducible.get_source_date_epoch_from_youngest_file(
            self.d, str(self.source))

    def test_git_metadata_does_not_change_epoch(self):
        metadata = self.write(".git/logs/HEAD", 1800000000)
        self.assertEqual(self.youngest(), 1000000000)
        os.utime(metadata, (1900000000, 1900000000))
        self.assertEqual(self.youngest(), 1000000000)

    def test_nested_git_directory_is_excluded(self):
        self.write("component/.git/index", 1800000000)
        self.write("component/component.c", 1100000000)
        self.assertEqual(self.youngest(), 1100000000)

    def test_other_hidden_directories_are_preserved(self):
        self.write(".config/generated.h", 1200000000)
        self.assertEqual(self.youngest(), 1200000000)
