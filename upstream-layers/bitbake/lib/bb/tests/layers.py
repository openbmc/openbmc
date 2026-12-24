#
# BitBake Tests for layer configuration handling (cookerdata.py)
#
# SPDX-License-Identifier: GPL-2.0-only
#

import logging
import os
import subprocess
import tempfile
import time
import types
import unittest

import bb
import bb.cookerdata
import bb.siggen
import bb.utils


class _LayerBuilder(bb.cookerdata.CookerDataBuilder):
    def __init__(self, topdir, skip_fragments=True):
        cfg = types.SimpleNamespace(prefile=[], postfile=[], tracking=False,
                                    skip_fragments=skip_fragments, env={})
        super().__init__(cfg)
        self.topdir = topdir

    def _findLayerConf(self, data):
        return os.path.join(self.topdir, "conf", "bblayers.conf")


class LayerTestBase(unittest.TestCase):
    skip_fragments = True

    CORE_CONF = """\
LAYERNAME = "core"
LAYERSERIES_CORENAMES = "series1 series2"
LAYERSERIES_COMPAT = "series1"
LAYERVERSION = "5"
LAYER_PASSTHROUGH_VARS_PREFIXES = "PASSVAR"
"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="bblayertest")
        self.topdir = os.path.realpath(self._tmp.name)
        self.layers = []
        self.bblayers_extra = ""
        self.add_layer("core", self.CORE_CONF)
        # bitbake.conf and base.bbclass are found through the BBPATH that is
        # constructed from the layers
        self.write("core/conf/bitbake.conf", 'CACHE = "${TOPDIR}/cache"\n')
        self.write("core/classes/base.bbclass", "")

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, relpath, content):
        path = os.path.join(self.topdir, relpath)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(content)
        return path

    def path(self, name):
        return os.path.join(self.topdir, name)

    def add_layer(self, dirname, conf, listed=True):
        self.write(os.path.join(dirname, "conf", "layer.conf"), conf)
        if listed:
            self.layers.append(self.path(dirname))
        return self.path(dirname)

    def simple_layer(self, name, extra="", dirname=None):
        conf = 'LAYERNAME = "%s"\nLAYERSERIES_COMPAT = "series1"\n%s' % (name, extra)
        return self.add_layer(dirname or name, conf)

    def parse(self):
        self.write("conf/bblayers.conf",
                   'BBLAYERS = "%s"\n%s' % (" ".join(self.layers), self.bblayers_extra))
        builder = _LayerBuilder(self.topdir, self.skip_fragments)
        return builder.parseConfigurationFiles([], [])

    def parse_fails(self, *expected):
        """Parse expecting failure; check each expected string is logged."""
        with self.assertLogs("BitBake", level="ERROR") as logs:
            with self.assertRaises(bb.BBHandledException):
                self.parse()
        output = "\n".join(logs.output)
        for e in expected:
            self.assertIn(e, output)
        return output


class LayerDataTest(LayerTestBase):

    def test_basic_layerdata(self):
        a = self.simple_layer("a", 'LAYERDEPENDS = "core"\nLAYERVERSION = "3"\n')
        d, layerdata = self.parse()
        self.assertEqual(set(layerdata), {"core", "a"})
        self.assertEqual(layerdata["a"].path, a)
        self.assertEqual(layerdata["a"].version, "3")
        self.assertEqual(layerdata["a"].compat, {"series1"})
        self.assertEqual(list(layerdata["a"].depends), ["core"])
        self.assertEqual(layerdata["core"].version, "5")
        self.assertEqual(d.getVar("LAYERDIR_a"), a)
        self.assertEqual(d.getVar("LAYERDIR_core"), self.path("core"))
        self.assertEqual(d.getVar("LAYERSERIES_CORENAMES"), "series1 series2")
        self.assertEqual(set(d.getVar("layerdata", False)), set(layerdata))

    def test_default_version(self):
        self.simple_layer("a")
        _, layerdata = self.parse()
        self.assertEqual(layerdata["a"].version, "1")

    def test_suffixed_variables(self):
        # The old <VAR>_<layername> forms are still accepted
        self.add_layer("a", 'LAYERNAME = "a"\nLAYERSERIES_COMPAT_a = "series1"\n'
                            'LAYERDEPENDS_a = "core"\nLAYERVERSION_a = "7"\n')
        _, layerdata = self.parse()
        self.assertEqual(layerdata["a"].compat, {"series1"})
        self.assertEqual(list(layerdata["a"].depends), ["core"])
        self.assertEqual(layerdata["a"].version, "7")

    def test_trailing_slash_and_symlink(self):
        self.simple_layer("a")
        os.symlink(self.path("a"), self.path("a-link"))
        self.layers[-1] = self.path("a-link") + "/"
        _, layerdata = self.parse()
        self.assertEqual(layerdata["a"].path, self.path("a"))

    def test_layerdata_repr_stable(self):
        # repr() feeds the cache hash so must not depend on set ordering
        self.simple_layer("a", 'LAYERSERIES_COMPAT = "s3 s1 s2"\n')
        self.simple_layer("b", 'LAYERSERIES_COMPAT = "s2 s1 s3"\n')
        self.CORE_CONF = self.CORE_CONF.replace("series1 series2", "s1")
        self.write("core/conf/layer.conf", self.CORE_CONF.replace('COMPAT = "series1"', 'COMPAT = "s1"'))
        _, layerdata = self.parse()
        self.assertIn("compat=['s1', 's2', 's3']", repr(layerdata["a"]))
        self.assertEqual(repr(layerdata["a"]).replace(self.path("a"), "X"),
                         repr(layerdata["b"]).replace(self.path("b"), "X"))


class LayerErrorTest(LayerTestBase):

    def test_missing_layername(self):
        self.add_layer("a", 'LAYERSERIES_COMPAT = "series1"\n')
        self.parse_fails("does not set LAYERNAME")

    def test_duplicate_layername(self):
        self.simple_layer("a")
        self.simple_layer("a", dirname="a2")
        self.parse_fails("LAYERNAME a is used by both")

    def test_nested_layers(self):
        self.simple_layer("a")
        self.simple_layer("inner", dirname="a/inner")
        self.parse_fails("Layers can't nest")

    def test_sibling_prefix_is_not_nesting(self):
        # /x/a and /x/ab share a string prefix but are not nested
        self.simple_layer("a")
        self.simple_layer("ab")
        _, layerdata = self.parse()
        self.assertEqual(set(layerdata), {"core", "a", "ab"})

    def test_missing_compat(self):
        self.add_layer("a", 'LAYERNAME = "a"\n')
        self.parse_fails("Layer a should set LAYERSERIES_COMPAT")

    def test_incompatible_series(self):
        self.add_layer("a", 'LAYERNAME = "a"\nLAYERSERIES_COMPAT = "oldseries"\n')
        self.parse_fails("Layer a is not compatible with the core layer")

    def test_compat_any_supported_series(self):
        self.add_layer("a", 'LAYERNAME = "a"\nLAYERSERIES_COMPAT = "oldseries series2"\n')
        _, layerdata = self.parse()
        self.assertIn("a", layerdata)

    def test_no_corenames(self):
        self.write("core/conf/layer.conf",
                   'LAYERNAME = "core"\nLAYERSERIES_COMPAT = "series1"\n')
        self.parse_fails("No layer sets LAYERSERIES_CORENAMES")

    def test_missing_dependency(self):
        self.simple_layer("a", 'LAYERDEPENDS = "core missing"\n')
        self.parse_fails("Layer a depends on missing but that layer isn't configured")

    def test_dependency_version_ok(self):
        self.simple_layer("a", 'LAYERDEPENDS = "core (>= 5)"\n')
        _, layerdata = self.parse()
        self.assertEqual(layerdata["a"].depends, {"core": [">= 5"]})

    def test_dependency_version_mismatch(self):
        self.simple_layer("a", 'LAYERDEPENDS = "core (>= 6)"\n')
        self.parse_fails("Layer 'a' depends on version >= 6 of layer 'core', but version 5")

    def test_recommends_absent_layer_ok(self):
        self.simple_layer("a", 'LAYERRECOMMENDS = "missing (>= 1)"\n')
        _, layerdata = self.parse()
        self.assertIn("missing", layerdata["a"].recommends)

    def test_recommends_version_mismatch(self):
        self.simple_layer("a", 'LAYERRECOMMENDS = "core (< 5)"\n')
        self.parse_fails("Layer 'a' recommends version < 5 of layer 'core', but version 5")

    def test_circular_dependency(self):
        self.simple_layer("a", 'LAYERDEPENDS = "b"\n')
        self.simple_layer("b", 'LAYERDEPENDS = "a"\n')
        self.parse_fails("Circular dependencies found from LAYERDEPENDS")

    def test_all_errors_reported(self):
        # Errors are collected and reported together rather than one per run
        self.add_layer("a", 'LAYERSERIES_COMPAT = "series1"\n')
        self.simple_layer("b", 'LAYERDEPENDS = "missing"\n')
        self.parse_fails("does not set LAYERNAME", "Layer b depends on missing")


class LayerOrderingTest(LayerTestBase):

    def test_bbpath_and_bbfiles_follow_dependencies(self):
        # Listed in bblayers.conf in an order unrelated to the dependencies
        self.simple_layer("top", 'LAYERDEPENDS = "mid"\n')
        self.simple_layer("mid", 'LAYERDEPENDS = "core"\n')
        d, _ = self.parse()
        core, mid, top = self.path("core"), self.path("mid"), self.path("top")
        # Layers which depend on others come first in BBPATH so they can override
        self.assertEqual(d.getVar("BBPATH"), ":".join([self.topdir, top, mid, core]))
        self.assertEqual(d.getVar("BBFILES").split(),
                         [core + "/recipes*", mid + "/recipes*", top + "/recipes*"])

    def test_ordering_independent_of_bblayers_order(self):
        self.simple_layer("a", 'LAYERDEPENDS = "core"\n')
        self.simple_layer("b", 'LAYERDEPENDS = "core"\n')
        d1, _ = self.parse()
        self.layers.reverse()
        d2, _ = self.parse()
        self.assertEqual(d1.getVar("BBPATH"), d2.getVar("BBPATH"))
        self.assertEqual(d1.getVar("BBFILES"), d2.getVar("BBFILES"))

    def test_dynamic_recipes(self):
        a = self.simple_layer("a")
        self.simple_layer("b")
        os.makedirs(os.path.join(a, "dynamic-recipes", "b"))
        os.makedirs(os.path.join(a, "dynamic-recipes", "notpresent"))
        self.write("a/dynamic-recipes/README", "not a directory\n")
        d, _ = self.parse()
        bbfiles = d.getVar("BBFILES").split()
        self.assertIn(a + "/dynamic-recipes/b", bbfiles)
        self.assertNotIn(a + "/dynamic-recipes/notpresent", bbfiles)
        self.assertNotIn(a + "/dynamic-recipes/README", bbfiles)

    def test_layer_bbfiles_ignored(self):
        self.simple_layer("a", 'BBFILES += "${LAYERDIR}/other/*.bb"\n')
        with self.assertLogs("BitBake", level="WARNING") as logs:
            d, _ = self.parse()
        self.assertNotIn("other", d.getVar("BBFILES"))
        self.assertTrue(any("BBFILES now set automatically" in l for l in logs.output))

    def test_removed_collection_variables_warn(self):
        self.simple_layer("a", 'BBFILE_COLLECTIONS += "a"\nBBFILE_PRIORITY_a = "6"\n'
                               'BBFILE_PATTERN_a = "^${LAYERDIR}/"\n')
        with self.assertLogs("BitBake", level="WARNING") as logs:
            d, _ = self.parse()
        output = "\n".join(logs.output)
        for var in ("BBFILE_COLLECTIONS", "BBFILE_PRIORITY_a", "BBFILE_PATTERN_a"):
            self.assertIn("Support for %s was removed" % var, output)
            self.assertIsNone(d.getVar(var))


class LayerVariableTest(LayerTestBase):

    def test_non_passthrough_variable_ignored(self):
        self.simple_layer("a", 'SOMEVAR = "x"\n')
        with self.assertLogs("BitBake", level="WARNING") as logs:
            d, _ = self.parse()
        self.assertIsNone(d.getVar("SOMEVAR"))
        self.assertTrue(any("Variable SOMEVAR is set by" in l for l in logs.output))

    def test_passthrough_variable_set(self):
        self.simple_layer("a", 'PASSVAR_A = "x"\n')
        d, _ = self.parse()
        self.assertEqual(d.getVar("PASSVAR_A"), "x")

    def test_passthrough_variable_from_two_layers(self):
        # Neither value is in the base configuration, so they're space separated
        self.simple_layer("a", 'PASSVAR_A = "x"\n')
        self.simple_layer("b", 'PASSVAR_A = "y"\n')
        d, _ = self.parse()
        self.assertEqual(d.getVar("PASSVAR_A").split(), ["x", "y"])

    def test_passthrough_variable_append(self):
        self.bblayers_extra = 'PASSVAR_A = "base"\n'
        self.simple_layer("a", 'PASSVAR_A:append = " fromlayer"\n')
        d, _ = self.parse()
        self.assertEqual(d.getVar("PASSVAR_A"), "base fromlayer")

    def test_passthrough_variable_overwrite_error(self):
        self.bblayers_extra = 'PASSVAR_A = "base"\n'
        self.simple_layer("a", 'PASSVAR_A = "replaced"\n')
        self.parse_fails("Layer %s is overwriting variable PASSVAR_A" % self.path("a"))

    def test_unchanged_base_variable_ok(self):
        self.bblayers_extra = 'SOMEVAR = "base"\n'
        self.simple_layer("a")
        d, _ = self.parse()
        self.assertEqual(d.getVar("SOMEVAR"), "base")

    def test_layer_internal_variables_not_exported(self):
        self.simple_layer("a")
        d, _ = self.parse()
        for var in ("LAYERNAME", "LAYERDIR", "LAYERSERIES_COMPAT", "LAYERVERSION"):
            self.assertIsNone(d.getVar(var), var)


class LayerUtilsTest(LayerTestBase):

    def test_get_file_layer(self):
        a = self.simple_layer("a")
        self.simple_layer("ab")
        d, _ = self.parse()
        self.assertEqual(bb.utils.get_file_layer(a + "/recipes/foo.bb", d), "a")
        self.assertEqual(bb.utils.get_file_layer(self.path("ab") + "/classes/x.bbclass", d), "ab")
        self.assertEqual(bb.utils.get_file_layer(self.path("core") + "/conf/bitbake.conf", d), "core")
        self.assertIsNone(bb.utils.get_file_layer(self.topdir + "/elsewhere/foo.bb", d))
        # The layer directory itself isn't a file within the layer
        self.assertIsNone(bb.utils.get_file_layer(a, d))

    def test_get_file_layer_symlink(self):
        a = self.simple_layer("a")
        os.symlink(a, self.path("link"))
        d, _ = self.parse()
        self.assertEqual(bb.utils.get_file_layer(self.path("link") + "/recipes/foo.bb", d), "a")

    def test_have_layer(self):
        self.simple_layer("a")
        d, _ = self.parse()
        self.assertTrue(bb.utils.have_layer("a", d))
        self.assertFalse(bb.utils.have_layer("missing", d))
        self.assertEqual(bb.utils.have_layer("a", d, "yes", "no"), "yes")
        self.assertEqual(bb.utils.have_layer("missing", d, "yes", "no"), "no")


class LayerVarsConfTest(LayerTestBase):

    def test_layervars_scoped_to_layer(self):
        # conf/layervars.conf applies only to recipes from its own layer
        self.simple_layer("a")
        self.write("a/conf/layervars.conf", 'FROM_LAYERVARS = "a"\n')
        a_recipe = self.write("a/recipes/foo/foo_1.0.bb", "")
        core_recipe = self.write("core/recipes/bar/bar_1.0.bb", "")
        d, _ = self.parse()
        bb.parse.siggen = bb.siggen.init(d)
        da = bb.cookerdata.CookerDataBuilder._parse_recipe(bb.data.createCopy(d), a_recipe, [], "", "a")
        dc = bb.cookerdata.CookerDataBuilder._parse_recipe(bb.data.createCopy(d), core_recipe, [], "", "core")
        self.assertEqual(da[""].getVar("FROM_LAYERVARS"), "a")
        self.assertIsNone(dc[""].getVar("FROM_LAYERVARS"))


class FragmentsTest(LayerTestBase):
    skip_fragments = False

    # Mirrors the way OE-Core uses addfragments: it is called once before the
    # distro configuration (which a builtin fragment can select) and again
    # afterwards so the distro can enable fragments too
    BITBAKE_CONF = """\
CACHE = "${TOPDIR}/cache"
FRAGS_METADATA_VARS = "FRAG_SUMMARY"
FRAGS_BUILTIN = "distro:DISTRO"
addfragments conf/fragments FRAGMENTS FRAGS_METADATA_VARS FRAGS_BUILTIN
include conf/distro/${DISTRO}.conf
addfragments conf/fragments FRAGMENTS FRAGS_METADATA_VARS FRAGS_BUILTIN
"""

    def setUp(self):
        super().setUp()
        self.write("core/conf/bitbake.conf", self.BITBAKE_CONF)
        self.write("core/conf/fragments/a.conf",
                   'FRAG_SUMMARY = "Fragment a"\nFRAG_A = "set"\nCOUNT += "a"\n')
        self.write("core/conf/fragments/b.conf",
                   'FRAG_SUMMARY = "Fragment b"\nFRAG_B = "set"\nCOUNT += "b"\n')
        self.write("core/conf/distro/mydistro.conf",
                   'DISTRO_SET = "1"\nFRAGMENTS += "core/a"\n')

    def test_distro_fragment_applied(self):
        self.bblayers_extra = 'DISTRO = "mydistro"\n'
        d, _ = self.parse()
        self.assertEqual(d.getVar("DISTRO_SET"), "1")
        self.assertEqual(d.getVar("FRAG_A"), "set")
        self.assertEqual(d.getVarFlag("FRAG_SUMMARY", "core/a"), "Fragment a")
        self.assertIsNone(d.getVar("FRAG_SUMMARY"))

    def test_fragments_applied_once(self):
        # distro/mydistro and core/b are seen by both addfragments calls, and
        # core/a is enabled by both the user and the distro
        self.bblayers_extra = 'FRAGMENTS = "distro/mydistro core/b core/a"\n'
        d, _ = self.parse()
        self.assertEqual(d.getVar("DISTRO"), "mydistro")
        self.assertEqual(d.getVar("DISTRO_SET"), "1")
        self.assertEqual(d.getVar("COUNT").split(), ["b", "a"])

    def test_missing_distro_fragment_fatal(self):
        self.write("core/conf/distro/mydistro.conf", 'FRAGMENTS += "core/missing"\n')
        self.bblayers_extra = 'DISTRO = "mydistro"\n'
        with self.assertLogs("BitBake", level="ERROR") as logs:
            with self.assertRaises(bb.BBHandledException):
                self.parse()
        self.assertIn("core/missing", "\n".join(logs.output))

    def test_recommendation_satisfied_by_distro_fragment(self):
        self.simple_layer("other", 'LAYER_FRAGMENT_RECOMMENDS_ANY = "core/a"\n')
        self.bblayers_extra = 'DISTRO = "mydistro"\n'
        with self.assertNoLogs("BitBake", level="WARNING"):
            self.parse()

    def test_recommendation_needs_fragment_from_that_layer(self):
        # core/a is enabled, but the recommendation is for other/a
        self.simple_layer("other", 'LAYER_FRAGMENT_RECOMMENDS_ANY = "other/a"\n')
        self.write("other/conf/fragments/a.conf", 'FRAG_OTHER_A = "set"\n')
        self.bblayers_extra = 'DISTRO = "mydistro"\n'
        with self.assertLogs("BitBake", level="WARNING") as logs:
            self.parse()
        self.assertTrue(any("recommends one of the fragments" in l for l in logs.output), logs.output)

    def test_recommendation_satisfied_by_require(self):
        # The recommended fragment's file is pulled in with a plain require
        # rather than through FRAGMENTS, which still counts as enabled
        self.simple_layer("other", 'LAYER_FRAGMENT_RECOMMENDS_ANY = "core/b"\n')
        self.write("core/conf/distro/mydistro.conf",
                   'DISTRO_SET = "1"\nrequire conf/fragments/b.conf\n')
        self.bblayers_extra = 'DISTRO = "mydistro"\n'
        with self.assertNoLogs("BitBake", level="WARNING"):
            d, _ = self.parse()
        self.assertEqual(d.getVar("FRAG_B"), "set")

    def test_recommendation_warned_once(self):
        self.simple_layer("other", 'LAYER_FRAGMENT_RECOMMENDS_ANY = "core/b"\n')
        self.bblayers_extra = 'DISTRO = "mydistro"\n'
        with self.assertLogs("BitBake", level="WARNING") as logs:
            self.parse()
        warnings = [l for l in logs.output if "recommends one of the fragments" in l]
        self.assertEqual(len(warnings), 1, logs.output)

    def test_recommendation_not_checked_when_skipping_fragments(self):
        self.skip_fragments = True
        self.simple_layer("other", 'LAYER_FRAGMENT_RECOMMENDS_ANY = "core/b"\n')
        self.bblayers_extra = 'DISTRO = "mydistro"\n'
        with self.assertNoLogs("BitBake", level="WARNING"):
            d, _ = self.parse()
        self.assertIsNone(d.getVar("FRAG_A"))


class LayerVarsDefaultPreferenceTest(LayerTestBase):
    """
    End-to-end check that DEFAULT_PREFERENCE set in a layer's
    conf/layervars.conf changes which version of a recipe provided by several
    layers bitbake selects to build, and only for that layer's recipes.
    """

    bitbake = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "bin", "bitbake"))

    BITBAKE_CONF = """\
CACHE = "${TOPDIR}/cache"
PN = "${@bb.parse.vars_from_file(d.getVar('FILE', False),d)[0]}"
PV = "${@bb.parse.vars_from_file(d.getVar('FILE', False),d)[1] or '1.0'}"
PR = "r0"
PF = "${PN}-${PV}-${PR}"
PROVIDES = "${PN}"
TMPDIR = "${TOPDIR}/tmp"
STAMP = "${TMPDIR}/stamps/${PF}"
T = "${TMPDIR}/work/${PF}/temp"
B = "${TMPDIR}/work/${PF}"
BB_NUMBER_THREADS = "1"
"""

    BASE_CLASS = """\
python do_build() {
    with open(d.expand("${TOPDIR}/built.log"), "a") as f:
        f.write(d.expand("${PN} ${PV}\\n"))
}
addtask build
do_build[dirs] = "${B}"
do_build[nostamp] = True
do_build[deptask] = "do_build"
"""

    def setUp(self):
        super().setUp()
        self.write("core/conf/bitbake.conf", self.BITBAKE_CONF)
        self.write("core/classes/base.bbclass", self.BASE_CLASS)
        self.simple_layer("a", 'LAYERDEPENDS = "core"\n')
        self.simple_layer("b", 'LAYERDEPENDS = "core"\n')
        # foo: highest version in a, b has an older one
        self.write("core/recipes/foo/foo_1.0.bb", "")
        self.write("a/recipes/foo/foo_2.0.bb", "")
        self.write("b/recipes/foo/foo_1.5.bb", "")
        # qux: only in core and a, so b's layervars.conf must not affect it
        self.write("core/recipes/qux/qux_1.0.bb", "")
        self.write("a/recipes/qux/qux_2.0.bb", "")
        # bar depends on foo, checks dependency resolution picks the same foo
        self.write("core/recipes/bar/bar_1.0.bb", 'DEPENDS = "foo"\n')

    def tearDown(self):
        # Wait for the bitbake server to release the build directory
        deadline = time.monotonic() + 30
        while os.path.exists(os.path.join(self.topdir, "bitbake.lock")) and time.monotonic() < deadline:
            time.sleep(0.5)
        super().tearDown()

    def build(self, *targets):
        self.write("conf/bblayers.conf",
                   'BBLAYERS = "%s"\n%s' % (" ".join(self.layers), self.bblayers_extra))
        log = os.path.join(self.topdir, "built.log")
        if os.path.exists(log):
            os.remove(log)
        env = os.environ.copy()
        env.pop("BBPATH", None)
        proc = subprocess.run([self.bitbake] + list(targets), cwd=self.topdir, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              universal_newlines=True)
        if proc.returncode:
            self.fail("bitbake %s failed:\n%s" % (" ".join(targets), proc.stdout))
        with open(log) as f:
            return dict(line.split() for line in f)

    def test_no_layervars_selects_highest(self):
        self.assertEqual(self.build("foo", "qux"), {"foo": "2.0", "qux": "2.0"})

    def test_layervars_default_preference(self):
        self.write("b/conf/layervars.conf", 'DEFAULT_PREFERENCE = "1"\n')
        built = self.build("foo", "qux")
        # b's older foo now wins over a's newer one...
        self.assertEqual(built["foo"], "1.5")
        # ...but recipes from other layers are unaffected
        self.assertEqual(built["qux"], "2.0")

    def test_layervars_default_preference_dependency(self):
        # The same version is chosen when foo is pulled in through DEPENDS
        self.write("b/conf/layervars.conf", 'DEFAULT_PREFERENCE = "1"\n')
        self.assertEqual(self.build("bar"), {"foo": "1.5", "bar": "1.0"})

    def test_layervars_negative_default_preference(self):
        # A negative preference in a deprioritises its versions instead
        self.write("a/conf/layervars.conf", 'DEFAULT_PREFERENCE = "-1"\n')
        self.assertEqual(self.build("foo", "qux"), {"foo": "1.5", "qux": "1.0"})

    def test_preferred_version_overrides_layervars(self):
        self.write("b/conf/layervars.conf", 'DEFAULT_PREFERENCE = "1"\n')
        self.bblayers_extra = 'PREFERRED_VERSION_foo = "2.0"\n'
        self.assertEqual(self.build("foo")["foo"], "2.0")

    def test_layervars_change_invalidates_cache(self):
        # layervars.conf is a parse dependency of the layer's recipes, so
        # adding, changing or removing it must not leave stale cached results
        self.assertEqual(self.build("foo")["foo"], "2.0")
        conf = self.write("b/conf/layervars.conf", 'DEFAULT_PREFERENCE = "1"\n')
        self.assertEqual(self.build("foo")["foo"], "1.5")
        # Ensure the mtime changes even on filesystems with coarse timestamps
        st = os.stat(conf)
        self.write("b/conf/layervars.conf", 'DEFAULT_PREFERENCE = "0"\n')
        os.utime(conf, (st.st_atime + 2, st.st_mtime + 2))
        self.assertEqual(self.build("foo")["foo"], "2.0")
        os.remove(conf)
        self.write("b/conf/layervars.conf", 'DEFAULT_PREFERENCE = "1"\n')
        os.utime(conf, (st.st_atime + 4, st.st_mtime + 4))
        self.assertEqual(self.build("foo")["foo"], "1.5")
        os.remove(conf)
        self.assertEqual(self.build("foo")["foo"], "2.0")
