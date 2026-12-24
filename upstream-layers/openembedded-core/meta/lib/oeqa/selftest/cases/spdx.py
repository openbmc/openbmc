#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

import textwrap
import hashlib
from datetime import datetime, timezone
from oeqa.selftest.case import OESelftestTestCase
from oeqa.utils.commands import bitbake, get_bb_var, get_bb_vars
import oe.spdx30


class SPDX3CheckBase:
    """
    Base class for checking SPDX 3 based tests
    """

    def check_spdx_file(self, filename):
        self.assertExists(filename)

        # Read the file
        objset = oe.spdx30.SHACLObjectSet()
        with open(filename, "r") as f:
            d = oe.spdx30.JSONLDDeserializer()
            d.read(f, objset)

        return objset

    def check_recipe_spdx(self, target_name, spdx_path, *, task=None, extraconf=""):
        config = textwrap.dedent(
            f"""\
                INHERIT:remove = "create-spdx"
                INHERIT += "{self.SPDX_CLASS}"
                """
        ) + textwrap.dedent(extraconf)

        self.write_config(config)

        if task:
            bitbake(f"-c {task} {target_name}")
        else:
            bitbake(target_name)

        filename = spdx_path.format(
            **get_bb_vars(
                [
                    "DEPLOY_DIR_IMAGE",
                    "DEPLOY_DIR_SPDX",
                    "MACHINE",
                    "MACHINE_ARCH",
                    "SDKMACHINE",
                    "SDK_DEPLOY",
                    "SPDX_VERSION",
                    "SSTATE_PKGARCH",
                    "TOOLCHAIN_OUTPUTNAME",
                ],
                target_name,
            )
        )

        return self.check_spdx_file(filename)

    def check_objset_missing_ids(self, objset):
        for o in objset.foreach_type(oe.spdx30.SpdxDocument):
            doc = o
            break
        else:
            self.assertTrue(False, "Unable to find SpdxDocument")

        missing_ids = objset.missing_ids - set(i.externalSpdxId for i in doc.import_)
        if missing_ids:
            self.assertTrue(
                False,
                "The following SPDXIDs are unresolved:\n  " + "\n  ".join(missing_ids),
            )


class SPDX30Check(SPDX3CheckBase, OESelftestTestCase):
    SPDX_CLASS = "create-spdx-3.0"

    def test_base_files(self):
        self.check_recipe_spdx(
            "base-files",
            "{DEPLOY_DIR_SPDX}/{MACHINE_ARCH}/static/static-base-files.spdx.json",
            task="create_recipe_spdx",
        )
        self.check_recipe_spdx(
            "base-files",
            "{DEPLOY_DIR_SPDX}/{MACHINE_ARCH}/packages/package-base-files.spdx.json",
        )

    def test_world_sbom(self):
        objset = self.check_recipe_spdx(
            "meta-world-recipe-sbom",
            "{DEPLOY_DIR_IMAGE}/world-recipe-sbom.spdx.json",
        )

        # Document should be fully linked
        self.check_objset_missing_ids(objset)

    def test_gcc_include_source(self):
        objset = self.check_recipe_spdx(
            "gcc",
            "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/builds/build-gcc.spdx.json",
            extraconf="""\
                SPDX_INCLUDE_SOURCES = True
                """,
        )

        gcc_pv = get_bb_var("PV", "gcc")
        filename = f"gcc-{gcc_pv}/README"
        found = False
        for software_file in objset.foreach_type(oe.spdx30.software_File):
            if software_file.name == filename:
                found = True
                self.logger.info(
                    f"The spdxId of {filename} in build-gcc.spdx.json is {software_file.spdxId}"
                )
                break

        self.assertTrue(
            found, f"Not found source file {filename} in build-gcc.spdx.json\n"
        )

    def test_core_image_minimal(self):
        objset = self.check_recipe_spdx(
            "core-image-minimal",
            "{DEPLOY_DIR_IMAGE}/core-image-minimal-{MACHINE}.rootfs.spdx.json",
        )

        # Document should be fully linked
        self.check_objset_missing_ids(objset)

    def test_core_image_minimal_sdk(self):
        objset = self.check_recipe_spdx(
            "core-image-minimal",
            "{SDK_DEPLOY}/{TOOLCHAIN_OUTPUTNAME}.spdx.json",
            task="populate_sdk",
        )

        # Document should be fully linked
        self.check_objset_missing_ids(objset)

    def test_baremetal_helloworld(self):
        objset = self.check_recipe_spdx(
            "baremetal-helloworld",
            "{DEPLOY_DIR_IMAGE}/baremetal-helloworld-image-{MACHINE}.spdx.json",
            extraconf="""\
                TCLIBC = "baremetal"
                """,
        )

        # Document should be fully linked
        self.check_objset_missing_ids(objset)

    def test_extra_opts(self):
        HOST_SPDXID = "http://foo.bar/spdx/bar2"

        EXTRACONF = textwrap.dedent(
            f"""\
            SPDX_INVOKED_BY_name = "CI Tool"
            SPDX_INVOKED_BY_type = "software"

            SPDX_ON_BEHALF_OF_name = "John Doe"
            SPDX_ON_BEHALF_OF_type = "person"
            SPDX_ON_BEHALF_OF_id_email = "John.Doe@noreply.com"

            SPDX_PACKAGE_SUPPLIER_name = "ACME Embedded Widgets"
            SPDX_PACKAGE_SUPPLIER_type = "organization"

            SPDX_AUTHORS += "authorA"
            SPDX_AUTHORS_authorA_ref = "SPDX_ON_BEHALF_OF"

            SPDX_BUILD_HOST = "host"

            SPDX_IMPORTS += "host"
            SPDX_IMPORTS_host_spdxid = "{HOST_SPDXID}"

            SPDX_INCLUDE_BUILD_VARIABLES = True
            SPDX_INCLUDE_BITBAKE_PARENT_BUILD = True
            SPDX_INCLUDE_TIMESTAMPS = True

            SPDX_PRETTY = True
            """
        )
        extraconf_hash = hashlib.sha1(EXTRACONF.encode("utf-8")).hexdigest()

        objset = self.check_recipe_spdx(
            "core-image-minimal",
            "{DEPLOY_DIR_IMAGE}/core-image-minimal-{MACHINE}.rootfs.spdx.json",
            # Many SPDX variables do not trigger a rebuild, since they are
            # intended to record information at the time of the build. As such,
            # the extra configuration alone may not trigger a rebuild, and even
            # if it does, the task hash won't necessarily be unique. In order
            # to make sure rebuilds happen, but still allow these test objects
            # to be pulled from sstate (e.g. remain reproducible), change the
            # namespace prefix to include the hash of the extra configuration
            extraconf=textwrap.dedent(
                f"""\
                SPDX_NAMESPACE_PREFIX = "http://spdx.org/spdxdocs/{extraconf_hash}"
                """
            )
            + EXTRACONF,
        )

        # Document should be fully linked
        self.check_objset_missing_ids(objset)

        for o in objset.foreach_type(oe.spdx30.SoftwareAgent):
            if o.name == "CI Tool":
                break
        else:
            self.assertTrue(False, "Unable to find software tool")

        for o in objset.foreach_type(oe.spdx30.Person):
            if o.name == "John Doe":
                break
        else:
            self.assertTrue(False, "Unable to find person")

        for o in objset.foreach_type(oe.spdx30.Organization):
            if o.name == "ACME Embedded Widgets":
                break
        else:
            self.assertTrue(False, "Unable to find organization")

        for o in objset.foreach_type(oe.spdx30.SpdxDocument):
            doc = o
            break
        else:
            self.assertTrue(False, "Unable to find SpdxDocument")

        for i in doc.import_:
            if i.externalSpdxId == HOST_SPDXID:
                break
        else:
            self.assertTrue(False, "Unable to find imported Host SpdxID")

    def test_custom_annotation_vars(self):
        """
        Test that SPDX_CUSTOM_ANNOTATION_VARS properly creates annotations
        without runtime errors. This is a regression test for the bug where
        new_annotation() was called as a standalone function instead of as
        a method on build_objset, causing a NameError.

        The test verifies:
        1. The build completes successfully (no NameError)
        2. Each configured annotation variable appears exactly once
        3. The annotation values match the configured variables

        We check for exact equality (not >=) to prevent regressions where
        one annotation might appear multiple times while another is missing.
        """
        ANNOTATION_VAR1 = "TestAnnotation1"
        ANNOTATION_VAR2 = "TestAnnotation2"

        # This will fail with NameError if new_annotation() is called incorrectly
        objset = self.check_recipe_spdx(
            "base-files",
            "{DEPLOY_DIR_SPDX}/{MACHINE_ARCH}/builds/build-base-files.spdx.json",
            extraconf=textwrap.dedent(
                f"""\
                ANNOTATION1 = "{ANNOTATION_VAR1}"
                ANNOTATION2 = "{ANNOTATION_VAR2}"
                SPDX_CUSTOM_ANNOTATION_VARS = "ANNOTATION1 ANNOTATION2"
                """
            ),
        )

        # If we got here, the build succeeded (no NameError)
        # Now verify the annotations were actually created

        # Find the build element
        build = None
        for o in objset.foreach_type(oe.spdx30.build_Build):
            build = o
            break

        self.assertIsNotNone(build, "Unable to find Build element")

        # Find annotation objects that reference our build
        found_annotations = []
        for obj in objset.objects:  # <-- Remove parentheses
            if isinstance(obj, oe.spdx30.Annotation):
                if hasattr(obj, "subject") and build._id == obj.subject._id:
                    found_annotations.append(obj)

        # Check each annotation separately to ensure exactly one occurrence of each
        annotation1_count = 0
        annotation2_count = 0

        for annotation in found_annotations:
            if hasattr(annotation, "statement"):
                if f"ANNOTATION1={ANNOTATION_VAR1}" in annotation.statement:
                    annotation1_count += 1
                    self.logger.info(f"Found ANNOTATION1: {annotation.statement}")
                if f"ANNOTATION2={ANNOTATION_VAR2}" in annotation.statement:
                    annotation2_count += 1
                    self.logger.info(f"Found ANNOTATION2: {annotation.statement}")

        # Each annotation should appear exactly once
        self.assertEqual(
            annotation1_count,
            1,
            f"Expected exactly 1 occurrence of ANNOTATION1, found {annotation1_count}",
        )
        self.assertEqual(
            annotation2_count,
            1,
            f"Expected exactly 1 occurrence of ANNOTATION2, found {annotation2_count}",
        )

    def test_kernel_config_spdx(self):
        kernel_recipe = get_bb_var("PREFERRED_PROVIDER_virtual/kernel")
        spdx_file = f"build-{kernel_recipe}.spdx.json"
        spdx_path = f"{{DEPLOY_DIR_SPDX}}/{{SSTATE_PKGARCH}}/builds/{spdx_file}"

        # Make sure kernel is configured first
        bitbake(f"-c configure {kernel_recipe}")

        objset = self.check_recipe_spdx(
            kernel_recipe,
            spdx_path,
            task="do_create_spdx",
            extraconf="""\
                INHERIT += "create-spdx"
                SPDX_INCLUDE_KERNEL_CONFIG = True
                """,
        )

        # Check that at least one CONFIG_* entry exists
        found_kernel_config = False
        for build_obj in objset.foreach_type(oe.spdx30.build_Build):
            if getattr(build_obj, "build_buildType", "") == "https://openembedded.org/kernel-configuration":
                found_kernel_config = True
                self.assertTrue(
                    len(getattr(build_obj, "build_parameter", [])) > 0,
                    "Kernel configuration build_Build has no CONFIG_* entries"
                )
                break

        self.assertTrue(found_kernel_config, "Kernel configuration build_Build not found in SPDX output")

    def test_packageconfig_spdx(self):
        objset = self.check_recipe_spdx(
            "tar",
            "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/builds/build-tar.spdx.json",
            extraconf="""\
                SPDX_INCLUDE_PACKAGECONFIG = True
                """,
        )

        found_entries = []
        for build_obj in objset.foreach_type(oe.spdx30.build_Build):
            for param in getattr(build_obj, "build_parameter", []):
                if param.key.startswith("PACKAGECONFIG:"):
                    found_entries.append((param.key, param.value))

        self.assertTrue(
            found_entries,
            "No PACKAGECONFIG entries found in SPDX output for 'tar'"
        )

        for key, value in found_entries:
            self.assertIn(
                value, ["enabled", "disabled"],
                f"Unexpected PACKAGECONFIG value '{value}' for {key}"
            )

    def test_download_location_defensive_handling(self):
        """Test that download_location handling is defensive.

        Verifies SPDX generation succeeds and external references are
        properly structured when download_location retrieval works.
        """
        objset = self.check_recipe_spdx(
            "m4",
            "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/builds/build-m4.spdx.json",
        )

        found_external_refs = False
        for pkg in objset.foreach_type(oe.spdx30.software_Package):
            if pkg.externalRef:
                found_external_refs = True
                for ref in pkg.externalRef:
                    self.assertIsNotNone(ref.externalRefType)
                    self.assertIsNotNone(ref.locator)
                    self.assertGreater(len(ref.locator), 0, "Locator should have at least one entry")
                    for loc in ref.locator:
                        self.assertIsInstance(loc, str)
                break

        self.logger.info(
            f"External references {'found' if found_external_refs else 'not found'} "
            f"in SPDX output (defensive handling verified)"
        )

    def test_version_extraction_patterns(self):
        """Test that version extraction works for various package formats.

        Verifies that Git source downloads carry extracted versions and that
        the reported version strings are well-formed.
        """
        objset = self.check_recipe_spdx(
            "opkg-utils",
            "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/builds/build-opkg-utils.spdx.json",
        )

        # Collect all packages with versions
        packages_with_versions = []
        for pkg in objset.foreach_type(oe.spdx30.software_Package):
            if pkg.software_packageVersion:
                packages_with_versions.append((pkg.name, pkg.software_packageVersion))

        self.assertGreater(
            len(packages_with_versions), 0,
            "Should find packages with extracted versions"
        )

        for name, version in packages_with_versions:
            self.assertRegex(
                version,
                r"^[0-9a-f]{40}$",
                f"Expected Git source version for {name} to be a full SHA-1",
            )

        self.logger.info(f"Found {len(packages_with_versions)} packages with versions")

        # Log some examples for debugging
        for name, version in packages_with_versions[:5]:
            self.logger.info(f"  {name}: {version}")

        # Verify that versions follow expected patterns
        for name, version in packages_with_versions:
            # Version should not be empty
            self.assertIsNotNone(version)
            self.assertNotEqual(version, "")

            # Version should contain digits
            self.assertRegex(
                version,
                r'\d',
                f"Version '{version}' for package '{name}' should contain digits"
            )

    def test_gitsm_source_version(self):
        """Test that gitsm source downloads are enriched like git ones.

        git-submodule-test is fetched with gitsm://, so its source download
        must carry the SRCREV as version.
        """
        objset = self.check_recipe_spdx(
            "git-submodule-test",
            "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/builds/build-git-submodule-test.spdx.json",
        )

        srcrev = get_bb_var("SRCREV", "git-submodule-test")
        for pkg in objset.foreach_type(oe.spdx30.software_Package):
            location = pkg.software_downloadLocation or ""
            if location.startswith("git+https://git.yoctoproject.org/git-submodule-test"):
                self.assertEqual(pkg.software_packageVersion, srcrev)
                break
        else:
            self.fail("git-submodule-test gitsm source download not found")

    def test_git_purl_mappings_rerun_create_spdx(self):
        """Test that SPDX_GIT_PURL_MAPPINGS is part of the do_create_spdx signature.

        fastfloat is fetched from github.com. Build it with the default
        mapping, then map github.com to another PURL type: do_create_spdx
        must run again instead of restoring the first result from sstate.
        """
        spdx_path = "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/builds/build-fastfloat.spdx.json"
        location_prefix = "git+https://github.com/fastfloat/fast_float"
        srcrev = get_bb_var("SRCREV", "fastfloat")

        def source_purl(objset):
            for pkg in objset.foreach_type(oe.spdx30.software_Package):
                if (pkg.software_downloadLocation or "").startswith(location_prefix):
                    return pkg.software_packageUrl
            self.fail("fastfloat git source download not found")

        objset = self.check_recipe_spdx("fastfloat", spdx_path)
        self.assertEqual(source_purl(objset), f"pkg:github/fastfloat/fast_float@{srcrev}")

        objset = self.check_recipe_spdx(
            "fastfloat",
            spdx_path,
            extraconf='SPDX_GIT_PURL_MAPPINGS = "github.com:pkg:selftest"\n',
        )
        self.assertEqual(source_purl(objset), f"pkg:selftest/fastfloat/fast_float@{srcrev}")

    def test_release_date_source_date_epoch(self):
        """releaseTime should be derived from SDE_FILE via epochfile_read().

        This is recorded on the downloaded source software_Package objects
        produced by do_create_spdx (not the recipe-only do_create_recipe_spdx
        task), since the release date can only be known once sources are
        available and SOURCE_DATE_EPOCH has been computed.
        """
        objset = self.check_recipe_spdx(
            "tar",
            "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/builds/build-tar.spdx.json",
        )

        bitbake("tar -c unpack -f")
        sde_file = get_bb_var("SDE_FILE", "tar")
        with open(sde_file) as f:
            source_date_epoch = f.read()
        expected = datetime.fromtimestamp(int(source_date_epoch), tz=timezone.utc)

        pkg = None
        for candidate in objset.foreach_type(oe.spdx30.software_Package):
            if candidate.software_downloadLocation:
                pkg = candidate
                break

        self.assertIsNotNone(pkg, "Unable to find downloaded source software_Package")
        self.assertEqual(pkg.releaseTime, expected)

    def test_release_date_omitted_without_downloaded_source(self):
        """releaseTime only applies to downloaded source packages; recipes
        with only local file:// sources have none, and get no releaseTime."""
        # base-files only has file:// sources, so it has no downloaded
        # source software_Package and thus no releaseTime anywhere.
        objset = self.check_recipe_spdx(
            "base-files",
            "{DEPLOY_DIR_SPDX}/{MACHINE_ARCH}/builds/build-base-files.spdx.json",
        )

        for candidate in objset.foreach_type(oe.spdx30.software_Package):
            self.assertIsNone(candidate.releaseTime)

    def test_deploy_sbom(self):
        kernel_recipe = get_bb_var("PREFERRED_PROVIDER_virtual/kernel")

        objset = self.check_recipe_spdx(
            "virtual/kernel",
            f"{{DEPLOY_DIR_IMAGE}}/{kernel_recipe}-deploy-sbom.spdx.json",
        )

        # Document should be fully linked
        self.check_objset_missing_ids(objset)

    # hello-rs is a test recipe with a fixed SRCREV. It fetches its source
    # and one git dependency from github.com, and one crate.
    HELLO_RS_DOWNLOAD_PURLS = {
        "pkg:github/akiernan/hello-bin@d3d096eda182644868f8e7458dcfa538ff637db3",
        "pkg:github/akiernan/hello-lib@59c84574e844617043cf337bc8fa537cf87ad8ae",
        "pkg:cargo/figlet-rs@0.1.5",
    }

    def test_crate_package_identity(self):
        """Test that a crate download has its name, version and PURL."""
        objset = self.check_recipe_spdx(
            "hello-rs",
            "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/builds/build-hello-rs.spdx.json",
        )

        crates = [
            (pkg.name, pkg.software_packageVersion, pkg.software_packageUrl)
            for pkg in objset.foreach_type(oe.spdx30.software_Package)
            if (pkg.software_downloadLocation or "").startswith("https://static.crates.io/")
        ]
        self.assertEqual(crates, [("figlet-rs", "0.1.5", "pkg:cargo/figlet-rs@0.1.5")])

    def get_package_purls(self, extraconf=""):
        objset = self.check_recipe_spdx(
            "hello-rs",
            "{DEPLOY_DIR_SPDX}/{SSTATE_PKGARCH}/packages/package-hello-rs.spdx.json",
            extraconf=extraconf,
        )
        package = next(
            pkg
            for pkg in objset.foreach_type(oe.spdx30.software_Package)
            if pkg.name == "hello-rs"
        )
        purls = {
            e.identifier
            for e in package.externalIdentifier
            if e.externalIdentifierType == oe.spdx30.ExternalIdentifierType.packageUrl
        }
        return package.software_packageUrl, purls

    def test_download_purls_in_output_package(self):
        """Test that the output package gets the PURLs of its downloads."""
        package_purl, purls = self.get_package_purls()

        own_purls = get_bb_var("SPDX_PACKAGE_URLS", "hello-rs").split()
        self.assertEqual(package_purl, own_purls[0])
        self.assertEqual(purls, set(own_purls) | self.HELLO_RS_DOWNLOAD_PURLS)

    def test_download_purls_without_package_urls(self):
        """Test that a download PURL does not become the package PURL."""
        package_purl, purls = self.get_package_purls('SPDX_PACKAGE_URLS:pn-hello-rs = ""\n')

        self.assertIsNone(package_purl)
        self.assertEqual(purls, self.HELLO_RS_DOWNLOAD_PURLS)
