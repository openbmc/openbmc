# Same as rsinit-small, but always linked statically against musl. If the
# active TCLIBC is musl it is built in place; otherwise the build is delegated
# to the musl multiconfig named in RSINIT_MUSL_MC.
#
# RSINIT_MUSL_MC  Name of the musl multiconfig to delegate to if the active
#                 TCLIBC is not musl. Must appear in BBMULTICONFIG and its
#                 conf/multiconfig/<MC>.conf must set TCLIBC = "musl". The
#                 recipe is skipped if unset. Default "".
#
# RSINIT_MUSL_MC_DEPLOY_DIR  DEPLOY_DIR of the musl multiconfig, from which
#                 the delegated build picks up the result. Default matches
#                 TMPDIR = "${TOPDIR}/tmp-${RSINIT_MUSL_MC}". If the musl
#                 multiconfig deploys elsewhere, rsinit-tiny is skipped there
#                 and any build that needs it fails with the value to set.
#
# No ptests are provided, use rsinit-small with TCLIBC = "musl" instead.

require rsinit.inc
require rsinit-sizeopt.inc

RSINIT_MUSL_MC ??= ""
RSINIT_MUSL_MC_DEPLOY_DIR ??= "${TOPDIR}/tmp-${RSINIT_MUSL_MC}/deploy"

RSINIT_MUSL_MC_DEPLOY_DIR_IMAGE = "${RSINIT_MUSL_MC_DEPLOY_DIR}/images/${MACHINE}/${BPN}"

# "1" in the musl multiconfig, which hands the result off via do_deploy.
RSINIT_HANDOFF = "${@'1' if d.getVar('RSINIT_MUSL_MC') and d.getVar('BB_CURRENT_MC') == d.getVar('RSINIT_MUSL_MC') else ''}"

# Always a static musl binary, also if packaged by a non-musl multiconfig.
INSANE_SKIP:${PN} += "ldflags textrel"

inherit ${@'deploy' if d.getVar('RSINIT_HANDOFF') else ''}

do_deploy () {
    install -d ${DEPLOYDIR}/${BPN}
    install -m 0755 ${D}/init ${DEPLOYDIR}/${BPN}/init
}

rsinit_install_from_mc () {
    if [ ! -f ${RSINIT_MUSL_MC_DEPLOY_DIR_IMAGE}/init ]; then
        bbfatal "${RSINIT_MUSL_MC_DEPLOY_DIR_IMAGE}/init not found. Make sure the musl multiconfig '${RSINIT_MUSL_MC}' uses the same MACHINE."
    fi
    install -d ${D}
    install -m 0755 ${RSINIT_MUSL_MC_DEPLOY_DIR_IMAGE}/init ${D}/init
}

python () {
    musl_mc = d.getVar('RSINIT_MUSL_MC')
    pn = d.getVar('PN')

    # Configuration errors skip the recipe instead of failing the parse, so
    # they only fail builds that actually need rsinit-tiny.
    if d.getVar('RSINIT_HANDOFF'):
        if d.getVar('TCLIBC') != 'musl':
            raise bb.parse.SkipRecipe("RSINIT_MUSL_MC is '%s', but TCLIBC of "
                                      "that multiconfig is '%s'. Set TCLIBC "
                                      "= \"musl\" in conf/multiconfig/%s.conf."
                                      % (musl_mc, d.getVar('TCLIBC'), musl_mc))

        # The other multiconfig can't know where this one deploys to and
        # reads from RSINIT_MUSL_MC_DEPLOY_DIR instead, so make sure both
        # agree. Otherwise it would fail or pick up a stale init.
        mc_deploy_dir = os.path.normpath(d.getVar('RSINIT_MUSL_MC_DEPLOY_DIR'))
        deploy_dir = os.path.normpath(d.getVar('DEPLOY_DIR'))
        if mc_deploy_dir != deploy_dir:
            raise bb.parse.SkipRecipe("multiconfig '%s' deploys to '%s', but "
                                      "RSINIT_MUSL_MC_DEPLOY_DIR is '%s'. Set "
                                      "RSINIT_MUSL_MC_DEPLOY_DIR = \"%s\" in "
                                      "local.conf."
                                      % (musl_mc, deploy_dir, mc_deploy_dir,
                                         deploy_dir))

        bb.build.addtask('do_deploy', '', 'do_install', d)
        return

    # Built in place.
    if d.getVar('TCLIBC') == 'musl':
        return

    # TCLIBC is not musl: delegate to RSINIT_MUSL_MC.
    if not musl_mc:
        raise bb.parse.SkipRecipe("TCLIBC is not musl and RSINIT_MUSL_MC is "
                                  "not set. Point RSINIT_MUSL_MC at a musl "
                                  "multiconfig or use rsinit-small.")

    # Build in the musl multiconfig and pull its deploy output in. The
    # default multiconfig is named '' ('default' with older bitbake).
    cur_mc = d.getVar('BB_CURRENT_MC') or ''
    if cur_mc == 'default':
        cur_mc = ''
    d.setVarFlag('do_install', 'mcdepends',
                 'mc:%s:%s:%s:do_deploy' % (cur_mc, musl_mc, pn))

    # Nothing is compiled here: drop the toolchain dep and the build tasks.
    d.setVar('DEPENDS', '')
    bb.build.deltask('do_configure', d)
    bb.build.deltask('do_compile', d)

    # Repack the prebuilt musl artifact instead of running cargo's do_install.
    d.setVar('do_install', 'rsinit_install_from_mc\n')
}
