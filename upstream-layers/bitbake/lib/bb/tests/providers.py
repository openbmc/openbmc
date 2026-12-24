#
# BitBake Tests for the provider selection code (providers.py)
#
# SPDX-License-Identifier: GPL-2.0-only
#

import itertools
import logging
import unittest

import bb
import bb.data
import bb.providers


class FakeDataCache:
    """
    Minimal stand-in for the parsed recipe cache, holding only the fields
    that bb.providers reads.
    """
    def __init__(self):
        self.pkg_pn = {}
        self.pkg_fn = {}
        self.pkg_pepvpr = {}
        self.pkg_dp = {}
        self.preferred = {}

    def add(self, pn, pv, pe=None, pr="r0", dp=0, fn=None):
        if fn is None:
            fn = "/layer/recipes/%s/%s_%s.bb" % (pn, pn, pv)
        self.pkg_pn.setdefault(pn, []).append(fn)
        self.pkg_fn[fn] = pn
        self.pkg_pepvpr[fn] = (pe, pv, pr)
        self.pkg_dp[fn] = dp
        return fn


class PreferredVersionWildcardTest(unittest.TestCase):
    """
    Regression tests for PREFERRED_VERSION/REQUIRED_VERSION values ending in
    '%' which match more than one available version. The highest matching
    version must be selected, independently of the order the recipes were
    found in, rather than whichever matching file happened to come first.
    """

    def setUp(self):
        self.d = bb.data.init()
        # Silence the expected "not available" warnings in negative tests
        self.logger = logging.getLogger("BitBake.Provider")
        self.oldlevel = self.logger.level
        self.logger.setLevel(logging.CRITICAL)

    def tearDown(self):
        self.logger.setLevel(self.oldlevel)

    def make_cache(self, versions, pn="foo"):
        cache = FakeDataCache()
        files = {}
        for pv in versions:
            files[pv] = cache.add(pn, pv)
        return cache, files

    def best(self, cache, pn="foo"):
        # Returns (latest, latest_f, preferred_ver, preferred_file, required)
        return bb.providers.findBestProvider(pn, self.d, cache)

    def test_wildcard_selects_highest_match(self):
        self.d.setVar("PREFERRED_VERSION_foo", "1.%")
        cache, files = self.make_cache(["1.0", "1.2", "2.0"])
        _, _, pref_ver, pref_file, required = self.best(cache)
        self.assertEqual(pref_file, files["1.2"])
        self.assertEqual(pref_ver, (None, "1.2", "r0"))
        self.assertFalse(required)

    def test_wildcard_uses_version_ordering(self):
        # 1.10 > 1.9 > 1.2 by version comparison, but not by string comparison
        self.d.setVar("PREFERRED_VERSION_foo", "1.%")
        cache, files = self.make_cache(["1.2", "1.10", "1.9", "2.0"])
        _, _, _, pref_file, _ = self.best(cache)
        self.assertEqual(pref_file, files["1.10"])

    def test_wildcard_independent_of_recipe_order(self):
        self.d.setVar("PREFERRED_VERSION_foo", "1.%")
        versions = ["1.0", "1.1", "1.3", "2.0"]
        for order in itertools.permutations(versions):
            with self.subTest(order=order):
                cache, files = self.make_cache(order)
                _, _, pref_ver, pref_file, _ = self.best(cache)
                self.assertEqual(pref_file, files["1.3"])
                self.assertEqual(pref_ver, (None, "1.3", "r0"))

    def test_wildcard_pn_override(self):
        self.d.setVar("PREFERRED_VERSION:pn-foo", "1.%")
        cache, files = self.make_cache(["1.0", "1.5", "2.0"])
        _, _, _, pref_file, _ = self.best(cache)
        self.assertEqual(pref_file, files["1.5"])

    def test_wildcard_longer_prefix(self):
        # "1.2%" matches 1.2 and 1.2.x (and also 1.20), the highest wins
        self.d.setVar("PREFERRED_VERSION_foo", "1.2%")
        cache, files = self.make_cache(["1.2", "1.2.3", "1.2.10", "1.3"])
        _, _, _, pref_file, _ = self.best(cache)
        self.assertEqual(pref_file, files["1.2.10"])

    def test_wildcard_single_match(self):
        self.d.setVar("PREFERRED_VERSION_foo", "1.%")
        cache, files = self.make_cache(["1.4", "2.0", "3.0"])
        _, _, _, pref_file, _ = self.best(cache)
        self.assertEqual(pref_file, files["1.4"])

    def test_exact_version_unaffected(self):
        self.d.setVar("PREFERRED_VERSION_foo", "1.2")
        cache, files = self.make_cache(["1.0", "1.2", "1.3", "2.0"])
        _, _, _, pref_file, _ = self.best(cache)
        self.assertEqual(pref_file, files["1.2"])

    def test_wildcard_no_match_falls_back_to_latest(self):
        self.d.setVar("PREFERRED_VERSION_foo", "3.%")
        cache, files = self.make_cache(["1.0", "1.2", "2.0"])
        latest, latest_f, pref_ver, pref_file, required = self.best(cache)
        self.assertEqual(latest_f, files["2.0"])
        self.assertEqual(pref_file, files["2.0"])
        self.assertFalse(required)

    def test_required_wildcard_selects_highest_match(self):
        self.d.setVar("REQUIRED_VERSION_foo", "1.%")
        cache, files = self.make_cache(["1.0", "1.7", "2.0"])
        _, _, pref_ver, pref_file, required = self.best(cache)
        self.assertEqual(pref_file, files["1.7"])
        self.assertEqual(pref_ver, (None, "1.7", "r0"))
        self.assertTrue(required)

    def test_required_wildcard_no_match(self):
        self.d.setVar("REQUIRED_VERSION_foo", "3.%")
        cache, files = self.make_cache(["1.0", "2.0"])
        _, _, pref_ver, pref_file, required = self.best(cache)
        self.assertIsNone(pref_file)
        self.assertIsNone(pref_ver)
        self.assertTrue(required)

    def test_filterproviders_wildcard(self):
        # The same selection must be made through filterProviders(), which is
        # the path taken when resolving a build dependency
        self.d.setVar("PREFERRED_VERSION_foo", "1.%")
        cache, files = self.make_cache(["1.0", "1.2", "1.10", "2.0"])
        eligible, _ = bb.providers.filterProviders(list(files.values()), "foo", self.d, cache)
        self.assertEqual(eligible[0], files["1.10"])
