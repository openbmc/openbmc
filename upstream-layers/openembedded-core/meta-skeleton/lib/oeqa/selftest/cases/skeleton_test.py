from oeqa.selftest.case import OESelftestTestCase

class SkeletonTest(OESelftestTestCase):

    def test_skeleton_test(self):
        """
        Summary:  This is a fake test for meta-skeleton, for demo purposes.
        Expected: Expected result of the test should be described here.
        Product:  name of the layer here.
        Author:   Optional author name.
        """

        # You can run bitbake command with the bitbake() helper.
        bitbake('somerecipe -c sometask')

        # You can obtain variable values too.
        get_bb_var('SOMEVAR', 'somerecipe')

        # Otherwise, you can run specific commands, get the result.
        result = runCmd('somecommand')

        # And make some comparisons with it, using helpers from the pytest
        # Python module.
        self.assertEqual(result.output, "somestring")

        # See other tests in openembedded-core for more examples.
