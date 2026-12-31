# AGENTS.md — meta-zephyr

Guidance for AI agents working in the `meta-zephyr` repository.

meta-zephyr is a Yocto Project layer for building
[Zephyr RTOS](https://zephyrproject.org/) applications and tests with
BitBake. It depends on `openembedded-core` (`meta`) and `meta-openembedded`
(`meta-oe`, `meta-python`), and ships the `zephyr` DISTRO.

## Layer layout

- `meta-zephyr-core` (`LAYERNAME` `meta-zephyr-core`) — architecture-independent
  content:
  - `classes-recipe/zephyr.bbclass`, `zephyr-sample.bbclass`,
    `zephyrtest.bbclass`, `zephyr-qemuboot.bbclass` — build logic shared
    by all Zephyr recipes.
  - `classes/zephyr-flash-*.bbclass` — `do_flash_usb` support (DFU, pyOCD,
    bossac).
  - `conf/distro/zephyr.conf` — the `zephyr` DISTRO (newlib, Zephyr test
    target/suites).
  - `recipes-kernel/zephyr-kernel/` — Zephyr source, sample and test
    recipes.
  - `recipes-devtools/zephyr-sdk/` — the prebuilt Zephyr SDK toolchain.
  - `lib/oeqa/` — `testimage` controllers, runners and test cases.
  - `scripts/` — maintainer tooling (see below).
- `meta-zephyr-bsp` (`LAYERNAME` `meta-zephyr-bsp`) — machine configurations in
  `conf/machine/`.
  BSP-only changes (new boards, tunes, QEMU settings) belong here, not in
  `meta-zephyr-core`.

## Zephyr versions

- Each supported Zephyr release has a `zephyr-kernel-src-<ver>.inc`
  (pinned `SRCREV_*` for Zephyr and every West module) and a
  `zephyr-kernel-test-<ver>.inc` (per-version test list adjustments).
- `zephyr-kernel-src-<ver>.inc` is **generated** by
  `meta-zephyr-core/scripts/generate-version.py -v <ver>` from the
  upstream `west.yml` using `zephyr-kernel-src.inc.jinja`. Never hand-edit
  the generated `SRCREV`/`SRC_URI` lines; fix the template or script and
  regenerate. Requires `west` and `jinja2` on the host.
- The default version is set with `PREFERRED_VERSION_zephyr-kernel` in
  `meta-zephyr-core/recipes-kernel/zephyr-kernel/zephyr-kernel-version.inc`
  and `PREFERRED_VERSION_zephyr-sdk-native` in
  `meta-zephyr-core/conf/distro/zephyr.conf` (`conf/layer.conf` can no
  longer set these). Other layers and users select a different version by
  setting `PREFERRED_VERSION_zephyr-kernel` in `local.conf`, a distro or
  machine file, or a config fragment; a `.bbappend` is too late because
  the version selects the `-src`/`-test` include while the recipe is
  parsed. When adding or dropping a version,
  update these defaults, the matching `-src`/`-test` include files and any
  `bb.utils.vercmp_string()` guards in `zephyr-kernel-src.inc`.
- Patches applied to Zephyr live in `recipes-kernel/zephyr-kernel/files/`.
  Version-specific patches either carry the version in the filename
  (`0001-v4.4.0-...patch`) or are added conditionally with
  `bb.utils.vercmp_string()`. Every patch must have a valid
  `Upstream-Status:` header and be referenced from a recipe.

## Recipes

- Sample applications are small recipes in
  `recipes-kernel/zephyr-kernel/zephyr-<name>.bb` that
  `inherit zephyr-sample` and set `ZEPHYR_SRC_DIR` to the sample path
  under `${ZEPHYR_BASE}`. Follow `zephyr-helloworld.bb` for new samples.
- Out-of-tree applications in other layers should also
  `inherit zephyr-sample`; avoid changes that only work for in-tree
  samples.
- Toolchain selection is controlled by `ZEPHYR_TOOLCHAIN_VARIANT`
  (`cross-compile` uses the Yocto toolchain, `zephyr` uses the Zephyr SDK).
  Changes to toolchain handling must work with both variants.
- Boolean variables and task flags (`INHIBIT_DEFAULT_DEPS`,
  `INHIBIT_PACKAGE_STRIP`, `do_<task>[noexec]`, `do_<task>[nostamp]`,
  `[unexport]`, ...) must be set to bare `True` or `False`, not `"1"`;
  BitBake fails to parse the recipe otherwise.

## Layer configuration

- `conf/layer.conf` only sets `LAYERNAME`, `LAYERVERSION`,
  `LAYERSERIES_COMPAT`, `LAYERDEPENDS`/`LAYERRECOMMENDS` (using the new
  layer names, e.g. `oe-core`, `meta-oe-python`) and `addpylib`. BitBake
  derives `BBPATH`/`BBFILES` from the layers and ignores
  `BBFILE_COLLECTIONS`/`BBFILE_PATTERN`/`BBFILE_PRIORITY`.
- Other variables set in `conf/layer.conf` are ignored with a warning
  unless their prefix is in OE-core's `LAYER_PASSTHROUGH_VARS_PREFIXES`
  (`PREFERRED_PROVIDER` is, `PREFERRED_VERSION` is not). Put global
  settings in a distro/machine file or a `conf/fragments/` config
  fragment, and settings for this layer's recipes only in
  `conf/layervars.conf`.
- Recipes are picked up from `recipes*/` automatically; don't add new
  top-level recipe directories with other names.

## Machines

- A machine `<name>.conf` in `meta-zephyr-bsp/conf/machine/` maps to the
  Zephyr board through `ZEPHYR_BOARD` (defaults to `${MACHINE}`; override
  it when the Zephyr board name differs).
- QEMU machines `require conf/machine/include/qemu.inc`, add
  `zephyr-qemuboot` to `ZEPHYR_INHERIT_CLASSES` and set the `QB_*`
  variables needed by `runqemu`.
- New machines should get a `ci/<machine>.yml` kas file and a matching job
  in `.gitlab-ci.yml`; `ci/check-machine-coverage` reports machines without
  CI coverage.

## Branch model

- `master` tracks the Yocto Project release series under development.
- Release branches are named after Yocto releases (e.g. `wrynose`,
  `blacksail`). Each branch's `conf/layer.conf` sets
  `LAYERSERIES_COMPAT` to that release only; don't union values across
  branches.
- Each branch ships a `zephyr-<branch>.conf.json` bitbake-setup
  configuration pinning bitbake, openembedded-core, meta-openembedded and
  meta-zephyr to matching branches. The README dependency list, clone
  commands and bitbake-setup examples must match it.
- `master-next` stages commits pending merge into `master`; its history may
  be rewritten.
- Repo-wide changes (README, SECURITY.md, this file, CI, scripts) usually
  need to be sent for every active branch, with branch-specific values
  (branch names, bitbake version, release codename) adjusted.

## Building and testing

Use the bitbake-setup configuration for the branch (see `README.md`):

```
./bitbake/bin/bitbake-setup init --non-interactive \
  ./meta-zephyr/zephyr-<branch>.conf.json \
  zephyr-default distro/zephyr machine/qemu-x86
. ./bitbake-builds/zephyr-<branch>/build/init-build-env
bitbake zephyr-helloworld
runqemu nographic
```

- Build at least one affected sample for one affected machine; for core
  class or toolchain changes, build for more than one architecture (e.g.
  `qemu-x86` and `qemu-cortex-m3`) and with both toolchain variants.
- Runtime tests: add `IMAGE_CLASSES += "testimage"` and run
  `bitbake zephyr-kernel-test-<test> -c testimage` (or
  `zephyr-kernel-test-all`).
- CI is kas-based (`.gitlab-ci.yml`, `ci/*.yml`); `ci/check-warnings`
  fails a job on any BitBake warning, so new warnings are not acceptable.
- Run `yocto-check-layer` against `meta-zephyr-core` and
  `meta-zephyr-bsp` for changes to layer configuration.

## Making changes

- No web PR workflow. The project uses **patches on mailing lists**
  (yocto-patches@lists.yoctoproject.org). Don't assume GitHub PR
  conventions apply.
- Subject prefix must be `[meta-zephyr][<BRANCH_NAME>][PATCH]`, e.g.
  `git format-patch --subject-prefix="meta-zephyr][<branch>][PATCH"`. Cc the
  maintainers listed in `README.md`. Use `--cover-letter` for series with
  more than one patch.
- One Git commit per logical change (e.g., one commit per recipe
  added/upgraded, separate commits for a new file and its README update).
- Commit message format:
  - Summary line prefixed with the recipe name, class or short file path,
    e.g. `zephyr-kernel: fix cross compliation` or
    `zephyr.bbclass: Add support for Zephyr snippets`.
    Check `git log --oneline <path>` for the prefix convention already in use.
  - Body explains what/why/how, and how it was tested.
  - Prefer explaining *why* a change was made over restating what's
    already visible in the diff, unless the diff is long/hard to follow
    or the reason for the change isn't known — in those cases, summarize
    what changed instead.
  - Be succinct: use as few sentences and lines as possible while still
    covering what/why/how. Cut restatements, filler, and any detail a
    reviewer wouldn't need (e.g. exact test-run counts, step-by-step
    narration). One short paragraph is usually enough; only add a second
    if a distinct point (e.g. testing) needs it.
  - The most relevant information about the change should be presented first.
  - Use `Reported-by`, `Suggested-by`, `Tested-by`, `Reviewed-by`, `Cc` tags
    where relevant.
- Contributions are under the MIT license (`COPYING.MIT`) unless stated
  otherwise.

### AI-generated code

- **Mandatory**: any AI-generated code/commit must add an `AI-Generated:`
  tag line in the commit message, placed *before* `Signed-off-by` (if present),
  naming the AI tool or framework and the specific AI model used, e.g.:

  ```
  component: Add the ability to ...

  AI-Generated: Copilot, GPT-5.5
  ```

- Also add a code comment or other in-patch indication that the code is
  AI-generated (recommended, not just the commit tag).
- **Mandatory** Do not automatically add a `Signed-off-by`. This tag must
  always be written by the human contributor, never by the AI tool — the
  DCO/Developer's Statement of Origin still applies in full.
- Contributor is responsible for confirming the AI tool's terms don't
  conflict with the project's open source license/IP policy, and that
  any third-party copyrighted material in the AI output is properly
  licensed before contributing it. See the Linux Foundation generative AI
  guidance: https://www.linuxfoundation.org/legal/generative-ai.
- `Co-authored-by` should be omitted in favor of the `AI-Generated` tag.

When in doubt about a convention, grep `git log --oneline <path>` in the
target repo for precedent before inventing a new style.
