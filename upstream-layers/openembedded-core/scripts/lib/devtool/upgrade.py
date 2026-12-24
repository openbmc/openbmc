# Development tool - upgrade command plugin
#
# Copyright (C) 2014-2017 Intel Corporation
#
# SPDX-License-Identifier: GPL-2.0-only
#
"""Devtool upgrade plugin"""

import os
import sys
import re
import json
import shlex
import shutil
import subprocess
import tempfile
import textwrap
import logging
import argparse
import scriptutils
import errno
import bb

devtool_path = os.path.dirname(os.path.realpath(__file__)) + '/../../../meta/lib'
sys.path = sys.path + [devtool_path]

import oe.recipeutils
from devtool import standard
from devtool import exec_build_env_command, setup_tinfoil, DevtoolError, parse_recipe, use_external_build, update_unlockedsigs, check_prerelease_version, get_workspace_appends_dir, WORKSPACE_PREFERENCE_LINES

logger = logging.getLogger('devtool')

# Common changelog filenames found in upstream source trees (matched case-insensitively):
# changelog - util-linux, coreutils, dbus, acpid, hdparm
# changelog.md - libslirp, ttyrun, python3-maturin, libjpeg-turbo
# changelog.rst - python3-pluggy, python3-packaging
# changes - openssl, python3-babel, icu, tcl
# changes.md - openssl
# changes.rst - python3-babel, python3-pathspec
# changes.txt - python3-lxml, icu
# news - systemd, glib-2.0, libxml2, dbus
# news.md - libxml2
# news.rst - python3-sphinx
# news.adoc - ccache
# history.md - python3-requests, python3-hatch-vcs
# history.rst - python3-idna, python3-docutils
# releases.md - rust, cargo (includes CVEs)
# whatsnew.txt - libsdl2
# perldelta.pod - perl
_CHANGELOG_BASENAMES = {
    'changelog', 'changelog.md', 'changelog.rst', 'changelog.txt',
    'changes', 'changes.md', 'changes.rst', 'changes.txt',
    'news', 'news.md', 'news.rst', 'news.adoc',
    'history', 'history.md', 'history.rst',
    'releasenotes.md', 'releasenotes.rst',
    'releases.md',
    'whatsnew.txt',
    'perldelta.pod',
}

# Path components indicating a bundled/vendored dependency rather than the
# recipe's own source, so its changelog-like files should not be mistaken
# for the recipe's own changes (e.g. third-party/mruby/NEWS.md in nghttp2).
_VENDORED_PATH_RE = re.compile(
    r'(^|/)(third[-_]party|vendor|vendored|external|extern|deps|3rdparty)(/|$)',
    re.IGNORECASE)

def _run(cmd, cwd=''):
    logger.debug("Running command %s> %s" % (cwd,cmd))
    result = subprocess.run(cmd, cwd=cwd or None, shell=True, capture_output=True,
                            text=True, errors='replace')
    if result.returncode != 0:
        raise bb.process.ExecutionError(cmd, result.returncode, result.stdout, result.stderr)
    return (result.stdout, result.stderr)

def _get_srctree(tmpdir):
    srctree = tmpdir
    dirs = os.listdir(tmpdir)
    if len(dirs) == 1:
        srctree = os.path.join(tmpdir, dirs[0])
    else:
        raise DevtoolError("Cannot determine where the source tree is after unpacking in {}: {}".format(tmpdir,dirs))
    return srctree

def _copy_source_code(orig, dest):
    for path in standard._ls_tree(orig):
        dest_dir = os.path.join(dest, os.path.dirname(path))
        bb.utils.mkdirhier(dest_dir)
        dest_path = os.path.join(dest, path)
        shutil.move(os.path.join(orig, path), dest_path)

def _remove_patch_dirs(recipefolder):
    for root, dirs, files in os.walk(recipefolder):
        for d in dirs:
            shutil.rmtree(os.path.join(root,d))

def _recipe_contains(rd, var):
    rf = rd.getVar('FILE')
    varfiles = oe.recipeutils.get_var_files(rf, [var], rd)
    for var, fn in varfiles.items():
        if fn and fn.startswith(os.path.dirname(rf) + os.sep):
            return True
    return False

def _rename_recipe_dirs(oldpv, newpv, path):
    for root, dirs, files in os.walk(path):
        # Rename directories with the version in their name
        for olddir in dirs:
            if olddir.find(oldpv) != -1:
                newdir = olddir.replace(oldpv, newpv)
                if olddir != newdir:
                    shutil.move(os.path.join(path, olddir), os.path.join(path, newdir))
        # Rename any inc files with the version in their name (unusual, but possible)
        for oldfile in files:
            if oldfile.endswith('.inc'):
                if oldfile.find(oldpv) != -1:
                    newfile = oldfile.replace(oldpv, newpv)
                    if oldfile != newfile:
                        bb.utils.rename(os.path.join(path, oldfile),
                              os.path.join(path, newfile))

def _rename_recipe_file(oldrecipe, pn, oldpv, newpv, path):
    oldrecipe = os.path.basename(oldrecipe)
    if oldrecipe.endswith('_%s.bb' % oldpv):
        newrecipe = '%s_%s.bb' % (pn, newpv)
        if oldrecipe != newrecipe:
            shutil.move(os.path.join(path, oldrecipe), os.path.join(path, newrecipe))
    else:
        newrecipe = oldrecipe
    return os.path.join(path, newrecipe)

def _rename_recipe_files(oldrecipe, pn, oldpv, newpv, path):
    _rename_recipe_dirs(oldpv, newpv, path)
    return _rename_recipe_file(oldrecipe, pn, oldpv, newpv, path)

def _write_append(rc, srctreebase, srctree, same_dir, no_same_dir, revs, copied, workspace, d):
    """Writes an append file"""
    if not os.path.exists(rc):
        raise DevtoolError("bbappend not created because %s does not exist" % rc)

    appendpath = get_workspace_appends_dir(workspace)
    if not os.path.exists(appendpath):
        bb.utils.mkdirhier(appendpath)

    brf = os.path.basename(os.path.splitext(rc)[0]) # rc basename

    srctree = os.path.abspath(srctree)
    pn = d.getVar('PN')
    af = os.path.join(appendpath, '%s.bbappend' % brf)
    with open(af, 'w') as f:
        f.write('FILESEXTRAPATHS:prepend := "${THISDIR}/${PN}:"\n\n')
        f.write('# srctreebase: %s\n' % srctreebase)
        f.write('inherit externalsrc\n')
        f.write(('# NOTE: We use pn- overrides here to avoid affecting'
                 'multiple variants in the case where the recipe uses BBCLASSEXTEND\n'))
        f.write('EXTERNALSRC:pn-%s = "%s"\n' % (pn, srctree))
        f.write(WORKSPACE_PREFERENCE_LINES)
        b_is_s = use_external_build(same_dir, no_same_dir, d)
        if b_is_s:
            f.write('EXTERNALSRC_BUILD:pn-%s = "%s"\n' % (pn, srctree))
        f.write('\n')
        if revs:
            for name, rev in revs.items():
                f.write('# initial_rev %s: %s\n' % (name, rev))
        if copied:
            f.write('# original_path: %s\n' % os.path.dirname(d.getVar('FILE')))
            f.write('# original_files: %s\n' % ' '.join(copied))
    return af

def _cleanup_on_error(rd, srctree):
    if os.path.exists(rd):
        shutil.rmtree(rd)
    srctree = os.path.abspath(srctree)
    if os.path.exists(srctree):
        shutil.rmtree(srctree)

def _upgrade_error(e, rd, srctree, keep_failure=False, extramsg=None):
    if not keep_failure:
        _cleanup_on_error(rd, srctree)
    logger.error(e)
    if extramsg:
        logger.error(extramsg)
    if keep_failure:
        logger.info('Preserving failed upgrade files (--keep-failure)')
    sys.exit(1)

def _get_uri(rd):
    srcuris = rd.getVar('SRC_URI').split()
    if not len(srcuris):
        raise DevtoolError('SRC_URI not found on recipe')
    # Get first non-local entry in SRC_URI - usually by convention it's
    # the first entry, but not always!
    srcuri = None
    for entry in srcuris:
        if not entry.startswith('file://'):
            srcuri = entry
            break
    if not srcuri:
        raise DevtoolError('Unable to find non-local entry in SRC_URI')
    srcrev = '${AUTOREV}'
    if '://' in srcuri:
        # Fetch a URL
        rev_re = re.compile(';rev=([^;]+)')
        res = rev_re.search(srcuri)
        if res:
            srcrev = res.group(1)
            srcuri = rev_re.sub('', srcuri)
    return srcuri, srcrev

def _extract_new_source(newpv, srctree, no_patch, srcrev, srcbranch, branch, keep_temp, tinfoil, rd):
    """Extract sources of a recipe with a new version"""
    import oe.patch

    def __run(cmd):
        """Simple wrapper which calls _run with srctree as cwd"""
        return _run(cmd, srctree)

    crd = rd.createCopy()

    pv = crd.getVar('PV')
    crd.setVar('PV', newpv)

    tmpsrctree = None
    uri, rev = _get_uri(crd)
    if srcrev:
        rev = srcrev
    paths = [srctree]
    if uri.startswith('git://') or uri.startswith('gitsm://'):
        __run('git fetch')
        __run('git checkout %s' % rev)
        __run('git tag -f --no-sign devtool-base-new')
        __run('git submodule update --recursive')
        __run('git submodule foreach \'git tag -f --no-sign devtool-base-new\'')
        (stdout, _) = __run('git submodule --quiet foreach \'echo $sm_path\'')
        paths += [os.path.join(srctree, p) for p in stdout.splitlines()]
        checksums = {}
        _, _, _, _, _, params = bb.fetch.decodeurl(uri)
        srcsubdir_rel = params.get('destsuffix', 'git')
        if not srcbranch:
            check_branch, check_branch_err = __run('git branch -r --contains %s' % srcrev)
            if not check_branch.strip():
                # srcrev is not on any remote branch (e.g. it is only reachable from a tag)
                raise DevtoolError('Revision %s was not found on any remote branch.\nIt may only be reachable through a tag' % srcrev)
            get_branch = [x.strip() for x in check_branch.splitlines()]
            # Remove HEAD reference point and drop remote prefix
            get_branch = [x.split('/', 1)[1] for x in get_branch if not x.startswith('origin/HEAD')]
            if len(get_branch) == 1:
                # If srcrev is on only ONE branch, then use that branch
                srcbranch = get_branch[0]
            elif 'main' in get_branch:
                # If srcrev is on multiple branches, then choose 'main' if it is one of them
                srcbranch = 'main'
            elif 'master' in get_branch:
                # Otherwise choose 'master' if it is one of the branches
                srcbranch = 'master'
            else:
                # If get_branch contains more than one objects, then display error and exit.
                mbrch = '\n  ' + '\n  '.join(get_branch)
                raise DevtoolError('Revision %s was found on multiple branches: %s\nPlease provide the correct branch in the devtool command with "--srcbranch" or "-B" option.' % (srcrev, mbrch))
    else:
        __run('git checkout devtool-base -b devtool-%s' % newpv)

        tmpdir = tempfile.mkdtemp(prefix='devtool')
        try:
            checksums, ftmpdir = scriptutils.fetch_url(tinfoil, uri, rev, tmpdir, logger, preserve_tmp=keep_temp)
        except scriptutils.FetchUrlFailure as e:
            raise DevtoolError(e)

        if ftmpdir and keep_temp:
            logger.info('Fetch temp directory is %s' % ftmpdir)

        tmpsrctree = _get_srctree(tmpdir)
        srctree = os.path.abspath(srctree)
        srcsubdir_rel = os.path.relpath(tmpsrctree, tmpdir)

        # Delete all sources so we ensure no stray files are left over
        for item in os.listdir(srctree):
            if item == '.git':
                continue
            itempath = os.path.join(srctree, item)
            if os.path.islink(itempath):
                os.remove(itempath)
            elif os.path.isdir(itempath):
                shutil.rmtree(itempath)
            else:
                os.remove(itempath)

        # Copy in new ones
        _copy_source_code(tmpsrctree, srctree)

        (stdout,_) = __run('git ls-files --modified --others')
        filelist = stdout.splitlines()
        pbar = bb.ui.knotty.BBProgress('Adding changed files', len(filelist))
        pbar.start()
        batchsize = 100
        for i in range(0, len(filelist), batchsize):
            batch = filelist[i:i+batchsize]
            __run('git add -f -A %s' % ' '.join(['"%s"' % item for item in batch]))
            pbar.update(i)
        pbar.finish()

        useroptions = []
        oe.patch.GitApplyTree.gitCommandUserOptions(useroptions, d=rd)
        __run('git %s commit -q -m "Commit of upstream changes at version %s" --allow-empty' % (shlex.join(useroptions), newpv))
        __run('git tag -f --no-sign devtool-base-%s' % newpv)

    revs = {}
    for path in paths:
        (stdout, _) = _run('git rev-parse HEAD', cwd=path)
        revs[os.path.relpath(path, srctree)] = stdout.rstrip()

    if no_patch:
        patches = oe.recipeutils.get_recipe_patches(crd)
        if patches:
            logger.warning('By user choice, the following patches will NOT be applied to the new source tree:\n  %s' % '\n  '.join([os.path.basename(patch) for patch in patches]))
    else:
        for path in paths:
            _run('git checkout devtool-patched -b %s' % branch, cwd=path)
            (stdout, _) = _run('git branch --list devtool-override-*', cwd=path)
            branches_to_rebase = [branch] + stdout.split()
            target_branch = revs[os.path.relpath(path, srctree)]

            for b in branches_to_rebase:
                logger.info("Rebasing {} onto {}".format(b, target_branch))
                _run('git checkout %s' % b, cwd=path)
                try:
                    _run('git rebase %s' % target_branch, cwd=path)
                except bb.process.ExecutionError as e:
                    if 'conflict' in e.stdout:
                        logger.warning('Command \'%s\' failed:\n%s\n\nYou will need to resolve conflicts in order to complete the upgrade.' % (e.command, e.stdout.rstrip()))
                        _run('git rebase --abort', cwd=path)
                    else:
                        logger.warning('Command \'%s\' failed:\n%s' % (e.command, e.stdout))

            _run('git checkout %s' % branch, cwd=path)

    if tmpsrctree:
        if keep_temp:
            logger.info('Preserving temporary directory %s' % tmpsrctree)
        else:
            shutil.rmtree(tmpsrctree)
            if tmpdir != tmpsrctree:
                shutil.rmtree(tmpdir)

    return (revs, checksums, srcbranch, srcsubdir_rel)

def _add_license_diff_to_recipe(path, diff):
    notice_text = """# FIXME: the LIC_FILES_CHKSUM values have been updated by 'devtool upgrade'.
# The following is the difference between the old and the new license text.
# Please update the LICENSE value if needed, and summarize the changes in
# the commit message via 'License-Update:' tag.
# (example: 'License-Update: copyright years updated.')
#
# The changes:
#
"""
    commented_diff = "\n".join(["# {}".format(l) for l in diff.split('\n')])
    with open(path, 'rb') as f:
        orig_content = f.read()
    with open(path, 'wb') as f:
        f.write(notice_text.encode())
        f.write(commented_diff.encode())
        f.write("\n#\n\n".encode())
        f.write(orig_content)

def _create_new_recipe(newpv, checksums, srcrev, srcbranch, srcsubdir_old, srcsubdir_new, workspace, tinfoil, rd, license_diff, new_licenses, srctree, keep_failure):
    """Creates the new recipe under workspace"""

    pn = rd.getVar('PN')
    path = os.path.join(workspace, 'recipes', pn)
    bb.utils.mkdirhier(path)
    copied, _ = oe.recipeutils.copy_recipe_files(rd, path, all_variants=True)
    if not copied:
        raise DevtoolError('Internal error - no files were copied for recipe %s' % pn)
    logger.debug('Copied %s to %s' % (copied, path))

    oldpv = rd.getVar('PV')
    if not newpv:
        newpv = oldpv
    origpath = rd.getVar('FILE')
    fullpath = _rename_recipe_files(origpath, pn, oldpv, newpv, path)
    logger.debug('Upgraded %s => %s' % (origpath, fullpath))

    newvalues = {}
    if _recipe_contains(rd, 'PV') and newpv != oldpv:
        newvalues['PV'] = newpv

    if srcrev:
        newvalues['SRCREV'] = srcrev

    if srcbranch:
        src_uri = oe.recipeutils.split_var_value(rd.getVar('SRC_URI', False) or '')
        changed = False
        replacing = True
        new_src_uri = []
        for entry in src_uri:
            try:
                scheme, network, path, user, passwd, params = bb.fetch.decodeurl(entry)
            except bb.fetch.MalformedUrl as e:
                raise DevtoolError("Could not decode SRC_URI: {}".format(e))
            if replacing and scheme in ['git', 'gitsm']:
                branch = params.get('branch', 'master')
                if rd.expand(branch) != srcbranch:
                    # Handle case where branch is set through a variable
                    res = re.match(r'\$\{([^}@]+)\}', branch)
                    if res:
                        newvalues[res.group(1)] = srcbranch
                        # We know we won't change SRC_URI now, so break out
                        break
                    else:
                        params['branch'] = srcbranch
                        entry = bb.fetch.encodeurl((scheme, network, path, user, passwd, params))
                        changed = True
                replacing = False
            new_src_uri.append(entry)
        if changed:
            newvalues['SRC_URI'] = ' '.join(new_src_uri)

    newvalues['PR'] = None

    # Work out which SRC_URI entries have changed in case the entry uses a name
    crd = rd.createCopy()
    crd.setVar('PV', newpv)
    for var, value in newvalues.items():
        crd.setVar(var, value)
    old_src_uri = (rd.getVar('SRC_URI') or '').split()
    new_src_uri = (crd.getVar('SRC_URI') or '').split()
    newnames = []
    addnames = []
    for newentry in new_src_uri:
        _, _, _, _, _, params = bb.fetch.decodeurl(newentry)
        if 'name' in params:
            newnames.append(params['name'])
            if newentry not in old_src_uri:
                addnames.append(params['name'])
    # Find what's been set in the original recipe
    oldnames = []
    oldsums = []
    noname = False
    for varflag in rd.getVarFlags('SRC_URI'):
        for checksum in checksums:
            if varflag.endswith('.' + checksum):
                name = varflag.rsplit('.', 1)[0]
                if name not in oldnames:
                    oldnames.append(name)
                oldsums.append(checksum)
            elif varflag == checksum:
                noname = True
                oldsums.append(checksum)
    # Even if SRC_URI has named entries it doesn't have to actually use the name
    if noname and addnames and addnames[0] not in oldnames:
        addnames = []
    # Drop any old names (the name actually might include ${PV})
    for name in oldnames:
        if name not in newnames:
            for checksum in oldsums:
                newvalues['SRC_URI[%s.%s]' % (name, checksum)] = None

    nameprefix = '%s.' % addnames[0] if addnames else ''

    # md5sum is deprecated, remove any traces of it. If it was the only old
    # checksum, then replace it with the default checksums.
    if 'md5sum' in oldsums:
        newvalues['SRC_URI[%smd5sum]' % nameprefix] = None
        oldsums.remove('md5sum')
        if not oldsums:
            oldsums = ["%ssum" % s for s in bb.fetch.SHOWN_CHECKSUM_LIST]

    for checksum in oldsums:
        newvalues['SRC_URI[%s%s]' % (nameprefix, checksum)] = checksums[checksum]

    if srcsubdir_new != srcsubdir_old:
        s_subdir_old = os.path.relpath(os.path.abspath(rd.getVar('S')), rd.getVar('WORKDIR'))
        s_subdir_new = os.path.relpath(os.path.abspath(crd.getVar('S')), crd.getVar('WORKDIR'))
        if srcsubdir_old == s_subdir_old and srcsubdir_new != s_subdir_new:
            # Subdir for old extracted source matches what S points to (it should!)
            # but subdir for new extracted source doesn't match what S will be
            newvalues['S'] = '${WORKDIR}/%s' % srcsubdir_new.replace(newpv, '${PV}')
            if crd.expand(newvalues['S']) == crd.expand('${WORKDIR}/${BP}'):
                # It's the default, drop it
                # FIXME what if S is being set in a .inc?
                newvalues['S'] = None
                logger.info('Source subdirectory has changed, dropping S value since it now matches the default ("${WORKDIR}/${BP}")')
            else:
                logger.info('Source subdirectory has changed, updating S value')

    if license_diff:
        newlicchksum = " ".join(["file://{}".format(l['path']) +
                                 (";beginline={}".format(l['beginline']) if l['beginline'] else "") +
                                 (";endline={}".format(l['endline']) if l['endline'] else "") +
                                 (";md5={}".format(l['actual_md5'])) for l in new_licenses])
        newvalues["LIC_FILES_CHKSUM"] = newlicchksum
        _add_license_diff_to_recipe(fullpath, license_diff)

    tinfoil.modified_files()
    try:
        rd = tinfoil.parse_recipe_file(fullpath, False)
    except bb.tinfoil.TinfoilCommandFailed as e:
        _upgrade_error(e, os.path.dirname(fullpath), srctree, keep_failure, 'Parsing of upgraded recipe failed')
    oe.recipeutils.patch_recipe(rd, fullpath, newvalues)

    return fullpath, copied


def _check_git_config():
    def getconfig(name):
        try:
            value = bb.process.run('git config %s' % name)[0].strip()
        except bb.process.ExecutionError as e:
            if e.exitcode == 1:
                value = None
            else:
                raise
        return value

    username = getconfig('user.name')
    useremail = getconfig('user.email')
    configerr = []
    if not username:
        configerr.append('Please set your name using:\n  git config --global user.name')
    if not useremail:
        configerr.append('Please set your email using:\n  git config --global user.email')
    if configerr:
        raise DevtoolError('Your git configuration is incomplete which will prevent rebases from working:\n' + '\n'.join(configerr))

def _extract_licenses(srcpath, recipe_licenses):
    licenses = []
    for url in recipe_licenses.split():
        license = {}
        (type, host, path, user, pswd, parm) = bb.fetch.decodeurl(url)
        license['path'] = path
        license['md5'] = parm.get('md5', '')
        license['beginline'], license['endline'] = 0, 0
        if 'beginline' in parm:
            license['beginline'] = int(parm['beginline'])
        if 'endline' in parm:
            license['endline'] = int(parm['endline'])
        license['text'] = []
        with open(os.path.join(srcpath, path), 'rb') as f:
            import hashlib
            actual_md5 = hashlib.md5()
            lineno = 0
            for line in f:
                lineno += 1
                if (lineno >= license['beginline']) and ((lineno <= license['endline']) or not license['endline']):
                    license['text'].append(line.decode(errors='ignore'))
                    actual_md5.update(line)
        license['actual_md5'] = actual_md5.hexdigest()
        licenses.append(license)
    return licenses

def _generate_license_diff(old_licenses, new_licenses):
    need_diff = False
    for l in new_licenses:
        if l['md5'] != l['actual_md5']:
            need_diff = True
            break
    if need_diff == False:
        return None

    import difflib
    diff = ''
    for old, new in zip(old_licenses, new_licenses):
        for line in difflib.unified_diff(old['text'], new['text'], old['path'], new['path']):
            diff = diff + line
    return diff

def _run_recipe_upgrade_extra_tasks(pn, rd, tinfoil):
    tasks = []
    for task in (rd.getVar('RECIPE_UPGRADE_EXTRA_TASKS') or '').split():
        logger.info('Running extra recipe upgrade task: %s' % task)
        res = tinfoil.build_targets(pn, task, handle_events=True)

        if not res:
            raise DevtoolError('Running extra recipe upgrade task %s for %s failed' % (task, pn))

def _resolve_rst_includes(content, srctree):
    """Resolve RST .. include:: directives by reading files from the source tree."""
    result = []
    for line in content.splitlines(True):
        m = re.match(r'^\.\.\s+include::\s+(.+)$', line)
        if m:
            basename = os.path.basename(m.group(1).strip())
            # Search for the file in the source tree
            for dirpath, _, filenames in os.walk(srctree):
                if basename in filenames:
                    fpath = os.path.join(dirpath, basename)
                    try:
                        with open(fpath, 'r', errors='replace') as f:
                            result.append(f.read())
                        break
                    except OSError:
                        pass
            else:
                result.append(line)
            continue
        result.append(line)
    return ''.join(result)


_GIT_LOG_COMMIT_RE = re.compile(r'^commit ([0-9a-f]{7,40})\b.*$', re.MULTILINE)

def _diff_git_log_changelog(old_content, new_content):
    """Diff a ChangeLog that is itself `git log` output (e.g. nghttp2),
    regenerated wholesale on every release. New commits get prepended, so
    old ones shift position even though unchanged, which a textual diff
    would wrongly show as removed/added lines. Compare commit hashes
    instead: hashes already in old_content are just moved, anything else
    is new. Returns the new commits' subject lines as one string, or
    None if either file doesn't look like git log output."""
    old_hashes = set(_GIT_LOG_COMMIT_RE.findall(old_content))
    new_commits = _GIT_LOG_COMMIT_RE.split(new_content)[1:]  # [hash, block, hash, block, ...]
    if not old_hashes or not new_commits:
        return None

    subjects = []
    for commit_hash, block in zip(new_commits[0::2], new_commits[1::2]):
        if commit_hash in old_hashes:
            continue
        # `git log` separates headers (Author:, Date:, etc.) from the
        # commit message with a blank line; drop the leading blank line
        # left over from splitting on "commit <hash>", then skip the
        # headers up to the next blank line to get just the message.
        lines = block.splitlines()
        while lines and not lines[0].strip():
            lines.pop(0)
        blank_at = next((i for i, l in enumerate(lines) if not l.strip()), len(lines))
        message_lines = [l.strip() for l in lines[blank_at:] if l.strip()]
        # Skip the 'Merge pull request ...' line GitHub adds as the first
        # message line of a merge commit; the actual change subject is the
        # next line, and keeping the merge line would duplicate it.
        subject = next((l for l in message_lines if not l.startswith('Merge pull request ')), None)
        if subject and (not subjects or subjects[-1] != subject):
            subjects.append(subject)
    return '\n'.join(subjects) if subjects else None


# GitHub PR references: trailing (#123) at end of line, or full URLs
_GITHUB_PR_RE = re.compile(r'\s*\(#[0-9]+\)\s*$|\s*https?://github\.com/[^/]+/[^/]+/(pull|issues)/[0-9]+\s*')
# Commit hash prefixes from git log --oneline: "abc1234 "
_COMMIT_HASH_RE = re.compile(r'^[0-9a-f]{7,40}\s+')
# A GNU ChangeLog entry: starts at either an entry header
# ("2026-08-24  Werner Koch  <wk@gnupg.org>") or a technical bullet
# ("* file.c (func): text" or "+ commit <hash>"), and extends through all
# wrapped continuation lines up to (but not including) the next blank line.
_GNU_CHANGELOG_ENTRY_RE = re.compile(
    r'^(?:\d{4}-\d{2}-\d{2}\s+.+<.+@.+>|\s*(?:\*\s|\+ commit [0-9a-f]{7,40}).*)'
    r'(?:\n(?!\s*$).*)*\n?',
    re.MULTILINE)
# NEWS-style release header + underline (glib/gtk family):
# "Changes in 0.11.0, 2026-09-12\n===============================\n"
_NEWS_RELEASE_HEADER_RE = re.compile(r'^Changes in .+,\s*\d{4}-\d{2}-\d{2}\s*\n=+\s*$', re.MULTILINE)

def _join_single_line_paragraphs(text):
    """Drop the blank line between two adjacent one-line paragraphs (each
    surrounded by blank lines), so lines left behind by GNU ChangeLog entry
    stripping read as one entry per line instead of double-spaced."""
    paragraphs = text.split('\n\n')
    out = [paragraphs[0]]
    prev_is_single_line = '\n' not in paragraphs[0]
    for para in paragraphs[1:]:
        this_is_single_line = '\n' not in para
        if prev_is_single_line and this_is_single_line:
            out[-1] += '\n' + para
        else:
            out.append(para)
        prev_is_single_line = this_is_single_line
    return '\n\n'.join(out)


def _cleanup_changelog(content):
    """Strip GitHub PR refs, commit hashes, GNU ChangeLog entries (headers
    and file/function bullets, plus their wrapped continuation lines) and
    NEWS-style 'Changes in X.Y.Z, DATE' release headers with their
    underline. Wrap lines over 80 chars, preserving indentation."""
    content = _NEWS_RELEASE_HEADER_RE.sub('', content)
    content = _GNU_CHANGELOG_ENTRY_RE.sub('', content)
    out = []
    for line in content.splitlines():
        line = _GITHUB_PR_RE.sub(' ', line)
        line = _COMMIT_HASH_RE.sub('', line)
        line = line.replace('\t', '').rstrip()
        stripped = line.lstrip()
        indent = line[:len(line) - len(stripped)]
        if len(line) > 80:
            if stripped.startswith('- '):
                indent += '  '
            line = textwrap.fill(line, width=80, subsequent_indent=indent)
        out.append(line)
    text = '\n'.join(out)
    # Entries removed above can leave 3+ blank newlines where a blank-line
    # separator butted up against a removed entry's own blank line;
    # collapse any such run down to a single blank line (2 newlines).
    text = re.sub(r'\n{3,}', '\n\n', text).strip()
    return _join_single_line_paragraphs(text)


def _extract_changelog(srctree, pn, old_ver, new_ver, old_tag, new_tag, workspace_path, is_git_source,
                       changelog_skip=False):
    """Extract changelog between old and new version using devtool git tags."""
    changelog_content = None
    changelog_fname = None

    # Try to find a changelog file that changed between versions
    try:
        stdout, _ = _run('git diff --name-only %s %s' % (old_tag, new_tag), srctree)
        changed_files = [f.strip() for f in stdout.splitlines() if f.strip()]
        # Exclude bundled/vendored dependencies; their changelogs are not
        # relevant to this recipe's own version bump.
        changed_files = [f for f in changed_files if not _VENDORED_PATH_RE.search(f)]

        # First pass: collect per-version release notes that changed
        # Matches files with a version number whose path suggests release notes
        # (e.g. Documentation/releases/v2.42-ReleaseNotes, docs/relnotes/2.53.0.adoc)
        parts = []
        source_files = []
        for fname in changed_files:
            if not re.search(r'\d+\.\d+', fname):
                continue
            if re.search(r'(releas|relnote|change|news|migrat)', fname, re.IGNORECASE):
                try:
                    file_content, _ = _run('git show %s' % shlex.quote('%s:%s' % (new_tag, fname)), srctree)
                except bb.process.ExecutionError:
                    try:
                        file_content, _ = _run('git show %s' % shlex.quote('%s:%s' % (old_tag, fname)), srctree)
                    except bb.process.ExecutionError:
                        continue
                if file_content.strip():
                    parts.append(file_content.strip())
                    source_files.append(fname)
        if parts:
            changelog_content = '\n\n'.join(parts)
            changelog_fname = ', '.join(source_files)

        # Second pass: pick the largest standard changelog file (NEWS, ChangeLog, etc.)
        if not changelog_content:
            for fname in changed_files:
                basename = os.path.basename(fname).lower()
                if basename in _CHANGELOG_BASENAMES:
                    candidate = None
                    try:
                        old_file, _ = _run('git show %s' % shlex.quote('%s:%s' % (old_tag, fname)), srctree)
                        new_file, _ = _run('git show %s' % shlex.quote('%s:%s' % (new_tag, fname)), srctree)
                        candidate = _diff_git_log_changelog(old_file, new_file)
                    except bb.process.ExecutionError:
                        pass
                    if candidate is None:
                        diff_out, _ = _run('git diff %s %s -- %s' % (old_tag, new_tag, shlex.quote(fname)), srctree)
                        added_lines = [line[1:] for line in diff_out.splitlines()
                                       if line.startswith('+') and not line.startswith('+++')]
                        candidate = '\n'.join(added_lines) if added_lines else None
                    if candidate and (not changelog_content or len(candidate) > len(changelog_content)):
                        changelog_content = candidate
                        changelog_fname = fname
    except bb.process.ExecutionError as e:
        logger.warning('Changelog file extraction failed: %s' % str(e))

    # For git sources, fall back to git log if no changelog file was found
    if not changelog_content and is_git_source:
        try:
            stdout, _ = _run('git log --oneline %s..%s' % (old_tag, new_tag), srctree)
            if stdout.strip():
                changelog_content = stdout.strip()
        except bb.process.ExecutionError as e:
            logger.warning('Changelog git log extraction failed: %s' % str(e))

    if not changelog_content:
        return None

    # Resolve RST .. include:: directives and strip comment blocks.
    # Only applied to .rst files to avoid mangling plain-text changelogs.
    if changelog_fname and any(f.endswith('.rst') for f in changelog_fname.split(', ')):
        changelog_content = _resolve_rst_includes(changelog_content, srctree)
        # Remove RST comments (.. without ::) and their indented continuation lines
        filtered = []
        in_comment = False
        for line in changelog_content.splitlines(True):
            if line.startswith('..') and '::' not in line:
                in_comment = True
            elif in_comment and (line.startswith('   ') or line.strip() == ''):
                pass
            else:
                in_comment = False
                filtered.append(line)
        changelog_content = ''.join(filtered)

    # Clean up content for readability and commit message use
    changelog_content = _cleanup_changelog(changelog_content)
    if not changelog_content:
        return None

    changelog_dir = os.path.join(workspace_path, 'changelogs')
    bb.utils.mkdirhier(changelog_dir)
    changelog_path = os.path.join(changelog_dir, '%s.txt' % pn)
    with open(changelog_path, 'w') as f:
        f.write(changelog_content)
        f.write('\n')

    # Metadata sidecar file: keeps upgrade/changelog details machine-readable
    # while the changelog text itself stays in the .txt file.
    metadata = {
        'package': pn,
        'old_version': old_ver,
        'new_version': new_ver,
        'changelog_file': os.path.basename(changelog_path),
        'changelog_source': changelog_fname.split(', ') if changelog_fname else None,
        # Hint from RECIPE_UPGRADE_CHANGELOG_SKIP: changelog is badly formed
        # for use in a commit message
        'changelog_skip': changelog_skip,
    }
    metadata_path = os.path.join(changelog_dir, '%s.json' % pn)
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=4)
        f.write('\n')

    return changelog_path

def upgrade(args, config, basepath, workspace):
    """Entry point for the devtool 'upgrade' subcommand"""

    if args.recipename in workspace:
        raise DevtoolError("recipe %s is already in your workspace" % args.recipename)
    if args.srcbranch and not args.srcrev:
        raise DevtoolError("If you specify --srcbranch/-B then you must use --srcrev/-S to specify the revision" % args.recipename)

    _check_git_config()

    tinfoil = setup_tinfoil(basepath=basepath, tracking=True)
    try:
        rd = parse_recipe(config, tinfoil, args.recipename, True)
        if not rd:
            return 1

        pn = rd.getVar('PN')
        if pn != args.recipename:
            logger.info('Mapping %s to %s' % (args.recipename, pn))
        if pn in workspace:
            raise DevtoolError("recipe %s is already in your workspace" % pn)

        if args.srctree:
            srctree = os.path.abspath(args.srctree)
        else:
            srctree = standard.get_default_srctree(config, pn)

        srctree_s = standard.get_real_srctree(srctree, rd.getVar('S'), rd.getVar('UNPACKDIR'))

        # try to automatically discover latest version and revision if not provided on command line
        if not args.version and not args.srcrev:
            version_info = oe.recipeutils.get_recipe_upstream_version(rd, args.stable)
            if version_info['version'] and not version_info['version'].endswith("new-commits-available"):
                args.version = version_info['version']
            if version_info['revision']:
                args.srcrev = version_info['revision']
        if not args.version and not args.srcrev:
            raise DevtoolError("Automatic discovery of latest version/revision failed - you must provide a version using the --version/-V option, or for recipes that fetch from an SCM such as git, the --srcrev/-S option.")

        standard._check_compatible_recipe(pn, rd)
        old_srcrev = rd.getVar('SRCREV')
        if old_srcrev == 'INVALID':
            old_srcrev = None
        if old_srcrev and not args.srcrev:
            raise DevtoolError("Recipe specifies a SRCREV value; you must specify a new one when upgrading")
        old_ver = rd.getVar('PV')
        if old_ver == args.version and old_srcrev == args.srcrev:
            raise DevtoolError("Current and upgrade versions are the same version")
        if args.version:
            if bb.utils.vercmp_string(args.version, old_ver) < 0:
                logger.warning('Upgrade version %s compares as less than the current version %s. If you are using a package feed for on-target upgrades or providing this recipe for general consumption, then you should increment PE in the recipe (or if there is no current PE value set, set it to "1")' % (args.version, old_ver))
            check_prerelease_version(args.version, 'devtool upgrade')

        rf = None
        license_diff = None
        try:
            logger.info('Extracting current version source...')
            rev1, srcsubdir1 = standard._extract_source(srctree, False, 'devtool-orig', False, config, basepath, workspace, args.fixed_setup, rd, tinfoil, no_overrides=args.no_overrides)
            old_licenses = _extract_licenses(srctree_s, (rd.getVar('LIC_FILES_CHKSUM') or ""))
            logger.info('Extracting upgraded version source...')
            rev2, checksums, srcbranch, srcsubdir2 = _extract_new_source(args.version, srctree, args.no_patch,
                                                    args.srcrev, args.srcbranch, args.branch, args.keep_temp,
                                                    tinfoil, rd)
            new_licenses = _extract_licenses(srctree_s, (rd.getVar('LIC_FILES_CHKSUM') or ""))
            license_diff = _generate_license_diff(old_licenses, new_licenses)
            rf, copied = _create_new_recipe(args.version, checksums, args.srcrev, srcbranch, srcsubdir1, srcsubdir2, config.workspace_path, tinfoil, rd, license_diff, new_licenses, srctree, args.keep_failure)
        except (bb.process.CmdError, DevtoolError) as e:
            recipedir = os.path.join(config.workspace_path, 'recipes', rd.getVar('PN'))
            _upgrade_error(e, recipedir, srctree, args.keep_failure)
        standard._add_md5(config, pn, os.path.dirname(rf))

        af = _write_append(rf, srctree, srctree_s, args.same_dir, args.no_same_dir, rev2,
                        copied, config.workspace_path, rd)
        standard._add_md5(config, pn, af)

        _run_recipe_upgrade_extra_tasks(pn, rd, tinfoil)

        update_unlockedsigs(basepath, workspace, args.fixed_setup, [pn])

        logger.info('Upgraded source extracted to %s' % srctree)
        logger.info('New recipe is %s' % rf)

        # Extract changelog between versions using the tags created by
        # _extract_new_source(): devtool-base-new for git, devtool-base-<pv> for tarballs
        is_git = old_srcrev is not None
        newpv = args.version or rd.getVar('PV')
        new_tag = 'devtool-base-new' if is_git else 'devtool-base-%s' % newpv
        changelog_skip = rd.getVar('BPN') in (rd.getVar('RECIPE_UPGRADE_CHANGELOG_SKIP') or '').split()
        changelog_file = _extract_changelog(srctree, pn, old_ver, newpv,
                                            'devtool-base', new_tag,
                                            config.workspace_path, is_git,
                                            changelog_skip)
        if changelog_file:
            logger.info('Changelog extracted to %s' % changelog_file)
            metadata_file = os.path.join(os.path.dirname(changelog_file), '%s.json' % pn)
            logger.info('Changelog metadata written to %s' % metadata_file)

        if license_diff:
            logger.info('License checksums have been updated in the new recipe; please refer to it for the difference between the old and the new license texts.')
        preferred_version = rd.getVar('PREFERRED_VERSION_%s' % rd.getVar('PN'))
        if preferred_version:
            logger.warning('Version is pinned to %s via PREFERRED_VERSION; it may need adjustment to match the new version before any further steps are taken' % preferred_version)
    finally:
        tinfoil.shutdown()
    return 0

def latest_version(args, config, basepath, workspace):
    """Entry point for the devtool 'latest_version' subcommand"""
    tinfoil = setup_tinfoil(basepath=basepath, tracking=True)
    try:
        rd = parse_recipe(config, tinfoil, args.recipename, True)
        if not rd:
            return 1
        version_info = oe.recipeutils.get_recipe_upstream_version(rd, args.stable)
        # "new-commits-available" is an indication that upstream never issues version tags
        if not version_info['version'].endswith("new-commits-available"):
            logger.info("Current version: {}".format(version_info['current_version']))
            logger.info("Latest version: {}".format(version_info['version']))
            if version_info['revision']:
                logger.info("Latest version's commit: {}".format(version_info['revision']))
        else:
            logger.info("Latest commit: {}".format(version_info['revision']))
    finally:
        tinfoil.shutdown()
    return 0

def check_upgrade_status(args, config, basepath, workspace):
    def _print_status(recipe):
        print("{:25} {:15} {:15} {} {} {}".format(   recipe['pn'],
                                                               recipe['cur_ver'],
                                                               recipe['status'] if recipe['status'] != 'UPDATE' else (recipe['next_ver'] if not recipe['next_ver'].endswith("new-commits-available") else "new commits"),
                                                               recipe['maintainer'],
                                                               recipe['revision'] if recipe['revision'] != 'N/A' else "",
                                                               "cannot be updated due to: %s" %(recipe['no_upgrade_reason']) if recipe['no_upgrade_reason'] else ""))
    if not args.recipe:
        logger.info("Checking the upstream status for all recipes may take a few minutes")
    results = oe.recipeutils.get_recipe_upgrade_status(args.recipe, args.stable)
    for recipegroup in results:
        upgrades = [r for r in recipegroup if r['status'] != 'MATCH']
        currents = [r for r in recipegroup if r['status'] == 'MATCH']
        if len(upgrades) > 1:
            print("These recipes need to be upgraded together {")
        for r in sorted(upgrades, key=lambda r:r['pn']):
            _print_status(r)
        if len(upgrades) > 1:
            print("}")
        for r in currents:
            if args.all:
                _print_status(r)

def register_commands(subparsers, context):
    """Register devtool subcommands from this plugin"""

    defsrctree = standard.get_default_srctree(context.config)

    parser_upgrade = subparsers.add_parser('upgrade', help='Upgrade an existing recipe',
                                           description='Upgrades an existing recipe to a new upstream version. Puts the upgraded recipe file into the workspace along with any associated files, and extracts the source tree to a specified location (in case patches need rebasing or adding to as a result of the upgrade).',
                                           group='starting')
    parser_upgrade.add_argument('recipename', help='Name of recipe to upgrade (just name - no version, path or extension)')
    parser_upgrade.add_argument('srctree',  nargs='?', help='Path to where to extract the source tree. If not specified, a subdirectory of %s will be used.' % defsrctree)
    parser_upgrade.add_argument('--stable', action="store_true", help='Only consider stable upstream releases')
    parser_upgrade.add_argument('--version', '-V', help='Version to upgrade to (PV). If omitted, latest upstream version will be determined and used, if possible.')
    parser_upgrade.add_argument('--srcrev', '-S', help='Source revision to upgrade to (useful when fetching from an SCM such as git)')
    parser_upgrade.add_argument('--srcbranch', '-B', help='Branch in source repository containing the revision to use (if fetching from an SCM such as git)')
    parser_upgrade.add_argument('--branch', '-b', default="devtool", help='Name for new development branch to checkout (default "%(default)s")')
    parser_upgrade.add_argument('--no-patch', action="store_true", help='Do not apply patches from the recipe to the new source code')
    parser_upgrade.add_argument('--no-overrides', '-O', action="store_true", help='Do not create branches for other override configurations')
    group = parser_upgrade.add_mutually_exclusive_group()
    group.add_argument('--same-dir', '-s', help='Build in same directory as source', action="store_true")
    group.add_argument('--no-same-dir', help='Force build in a separate build directory', action="store_true")
    parser_upgrade.add_argument('--keep-temp', action="store_true", help='Keep temporary directory (for debugging)')
    parser_upgrade.add_argument('--keep-failure', action="store_true", help='Keep failed upgrade recipe and associated files  (for debugging)')
    parser_upgrade.set_defaults(func=upgrade, fixed_setup=context.fixed_setup)

    parser_latest_version = subparsers.add_parser('latest-version', help='Report the latest version of an existing recipe',
                                                  description='Queries the upstream server for what the latest upstream release is (for git, tags are checked, for tarballs, a list of them is obtained, and one with the highest version number is reported)',
                                                  group='info')
    parser_latest_version.add_argument('recipename', help='Name of recipe to query (just name - no version, path or extension)')
    parser_latest_version.add_argument('--stable', action="store_true", help='Only consider stable upstream releases')
    parser_latest_version.set_defaults(func=latest_version)

    parser_check_upgrade_status = subparsers.add_parser('check-upgrade-status', help="Report upgradability for multiple (or all) recipes",
                                                        description="Prints a table of recipes together with versions currently provided by recipes, and latest upstream versions, when there is a later version available",
                                                        group='info')
    parser_check_upgrade_status.add_argument('recipe', help='Name of the recipe to report (omit to report upgrade info for all recipes)', nargs='*')
    parser_check_upgrade_status.add_argument('--stable', action="store_true", help='Only consider stable upstream releases')
    parser_check_upgrade_status.add_argument('--all', '-a', help='Show all recipes, not just recipes needing upgrade', action="store_true")
    parser_check_upgrade_status.set_defaults(func=check_upgrade_status)
