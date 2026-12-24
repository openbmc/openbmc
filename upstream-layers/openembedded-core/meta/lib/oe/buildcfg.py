
import os
import bb.process

def detect_revision(d):
    path = get_scmbasepath(d)
    return get_metadata_git_revision(path)

def detect_branch(d):
    path = get_scmbasepath(d)
    return get_metadata_git_branch(path)

def get_scmbasepath(d):
    return os.path.join(d.getVar('COREBASE'), 'meta')

def get_metadata_git_branch(path):
    return get_layer_git_status(path)[0]

def get_metadata_git_revision(path):
    return get_layer_git_status(path)[1]

def get_metadata_git_toplevel(path):
    try:
        toplevel, _ = bb.process.run(['git', 'rev-parse', '--show-toplevel'], cwd=path)
    except (bb.process.ExecutionError, bb.process.NotFoundError):
        return ""
    return toplevel.strip()

def get_metadata_git_remotes(path):
    try:
        remotes_list, _ = bb.process.run(['git', 'remote'], cwd=path)
        remotes = remotes_list.split()
    except (bb.process.ExecutionError, bb.process.NotFoundError):
        remotes = []
    return remotes

def get_metadata_git_remote_url(path, remote):
    try:
        uri, _ = bb.process.run(['git', 'remote', 'get-url', remote], cwd=path)
    except (bb.process.ExecutionError, bb.process.NotFoundError):
        return ""
    return uri.strip()

def get_metadata_git_describe(path):
    try:
        describe, _ = bb.process.run(['git', 'describe', '--tags', '--dirty'], cwd=path)
    except (bb.process.ExecutionError, bb.process.NotFoundError):
        return ""
    return describe.strip()

def is_layer_modified(path):
    return get_layer_git_status(path)[2]

def get_layer_git_status(path):
    """
    Return (branch, revision, modified) for the git repository containing
    path, from a single git command.

    branch is "HEAD" for a detached HEAD. branch and revision are
    "<unknown>" when path isn't in a git repository or the repository has
    no commits. modified is " -- modified" when tracked files have staged
    or unstaged changes, and also when path isn't in a git repository,
    otherwise "".
    """
    env = os.environ.copy()
    env['PSEUDO_UNLOAD'] = '1'
    try:
        status, _ = bb.process.run(['git', '--no-optional-locks', 'status', '--porcelain=v2', '--branch',
                                    '--untracked-files=no'], cwd=path, env=env)
    except (bb.process.ExecutionError, bb.process.NotFoundError):
        return '<unknown>', '<unknown>', " -- modified"

    branch = revision = '<unknown>'
    modified = ""
    for line in status.splitlines():
        # "# branch.oid 12d5bd23b1..." or "# branch.oid (initial)"
        if line.startswith('# branch.oid '):
            revision = line.split(' ', 2)[2]
        # "# branch.head master" or "# branch.head (detached)"
        elif line.startswith('# branch.head '):
            branch = line.split(' ', 2)[2]
            if branch == '(detached)':
                branch = 'HEAD'
        # Any entry line ("1 .M N... ...") is a staged or unstaged change
        elif not line.startswith('#'):
            modified = " -- modified"
    if revision == '(initial)':
        branch = revision = '<unknown>'
    return branch, revision, modified

def get_layer_revisions(d):
    layers = (d.getVar("BBLAYERS") or "").split()
    revisions = []
    for i in layers:
        branch, revision, modified = get_layer_git_status(i)
        revisions.append((i, os.path.basename(i), branch, revision, modified))
    return revisions
