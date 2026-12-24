# Copyright (C) 2013 - 2016 Intel Corporation
#
# SPDX-License-Identifier: MIT

# testsdk.bbclass enables testing for SDK and Extensible SDK
#
# To run SDK tests, run the commands:
# $ bitbake <image-name> -c populate_sdk
# $ bitbake <image-name> -c testsdk
#
# To run eSDK tests, run the commands:
# $ bitbake <image-name> -c populate_sdk_ext
# $ bitbake <image-name> -c testsdkext
#
# where "<image-name>" is an image like core-image-sato.

# List of test modules to run, or run all that can be found if unset
TESTSDK_SUITES ?= ""

TESTSDK_CLASS_NAME ?= "oeqa.sdk.testsdk.TestSDK"
TESTSDKEXT_CLASS_NAME ?= "oeqa.sdkext.testsdk.TestSDKExt"
TESTSDK_CASE_DIRS ?= "sdk"

RECIPE_HOSTTOOLS += "ip ping ps scp ssh stty"

def import_and_run(name, d):
    import importlib

    class_name = d.getVar(name)
    if class_name:
        module, cls = class_name.rsplit('.', 1)
        m = importlib.import_module(module)
        c = getattr(m, cls)()
        c.run(d)
    else:
        bb.warn('No tests were run because %s did not define a class' % name)

import_and_run[vardepsexclude] = "DATETIME BB_ORIGENV"

python do_testsdk() {
    import_and_run('TESTSDK_CLASS_NAME', d)
}
addtask testsdk
do_testsdk[nostamp] = True
do_testsdk[network] = True

python do_testsdkext() {
    import_and_run('TESTSDKEXT_CLASS_NAME', d)
}
addtask testsdkext
do_testsdkext[nostamp] = True
do_testsdkext[network] = True

python () {
    if d.getBool("TESTIMAGE_AUTO"):
        bb.build.addtask("testsdk", None, "do_populate_sdk", d)
        bb.build.addtask("testsdkext", None, "do_populate_sdk_ext", d)
}
