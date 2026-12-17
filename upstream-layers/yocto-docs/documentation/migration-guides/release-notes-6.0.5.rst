.. SPDX-License-Identifier: CC-BY-SA-2.0-UK

Release notes for Yocto-6.0.5 (Wrynose)
---------------------------------------

``dropbear`` added follow-up patches for :cve_nist:`2019-6111` now change
``scp -r host:dir <existing dir>`` to errors instead of doing something that could be exploited.

``python3-urllib3`` patches for :cve_nist:`2026-97687` may throw a new warning in a configuration that
will be unsupported in future release. User code will keep working but change might be needed to
avoid the warning.

``rsync`` has been updated to 3.5.1 to fix CVEs for which were too difficult to patch.


Security Fixes in Yocto-6.0.5
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

-  alsa-lib: Fix :cve_nist:`2026-90781`
-  bind: Fix :cve_nist:`2026-19033`, :cve_nist:`2026-19630`, :cve_nist:`2026-19662`,
   :cve_nist:`2026-19666`, :cve_nist:`2026-19667`, :cve_nist:`2026-19668`, :cve_nist:`2026-19941`,
   :cve_nist:`2026-75029`, :cve_nist:`2026-76163`, :cve_nist:`2026-77119`, :cve_nist:`2026-77692`,
   :cve_nist:`2026-78301`, :cve_nist:`2026-80274`, :cve_nist:`2026-81563`, :cve_nist:`2026-81736`,
   :cve_nist:`2026-94300`, :cve_nist:`2026-96888` and :cve_nist:`2026-97313`
-  bluez5: fix :cve_nist:`2026-19774`
-  boost: patch :cve_nist:`2023-34399`
-  curl: Fix :cve_nist:`2026-18924`, :cve_nist:`2026-80230`, :cve_nist:`2026-82208`,
   :cve_nist:`2026-86409`, :cve_nist:`2026-87864`, :cve_nist:`2026-92388` and :cve_nist:`2026-92389`
-  curl: Ignore :cve_nist:`2026-19931` if krb5 negotiate-auth not enabled
-  dropbear: Fix :cve_nist:`2019-6111` (follow-up fixes)
-  dropbear: Fix :cve_nist:`2026-35385`
-  expat: Fix :cve_nist:`2026-66046`, :cve_nist:`2026-76641`, :cve_nist:`2026-76956`,
   :cve_nist:`2026-76957`, :cve_nist:`2026-77214`, :cve_nist:`2026-93990` and
   :cve_nist:`2026-102633`
-  ffmpeg: Fix :cve_nist:`2026-66036` and :cve_nist:`2026-66041`
-  gcc: Fix :cve_nist:`2026-102010`
-  glib-2.0: Fix :cve_nist:`2026-16118`
-  glibc: Ignore :cve_nist:`2011-0536` and :cve_nist:`2025-0577`
-  glibc: Fix :cve_nist:`2026-86805` and :cve_nist:`2026-95818`
-  gnupg: Fix :cve_nist:`2026-105712`
-  gnutls: Fix :cve_nist:`2026-5260`, :cve_nist:`2026-42012`, :cve_nist:`2026-42013`,
   :cve_nist:`2026-42014` and :cve_nist:`2026-42015`
-  gnutls: Ignore :cve_nist:`2023-0361`
-  go: Fix :cve_nist:`2026-56857`, :cve_nist:`2026-56866`, :cve_nist:`2026-78659`,
   :cve_nist:`2026-78660`, :cve_nist:`2026-78663`, :cve_nist:`2026-78667`, :cve_nist:`2026-78669`,
   :cve_nist:`2026-94439`, :cve_nist:`2026-94440`, :cve_nist:`2026-94444`, :cve_nist:`2026-94447`,
   :cve_nist:`2026-94448`, :cve_nist:`2026-97030`, :cve_nist:`2026-97031`, :cve_nist:`2026-97032`
   and :cve_nist:`2026-111943`
-  graphene: Ignore :cve_nist:`2026-81281`
-  libarchive: Fix :cve_nist:`2026-15028`
-  libarchive: Ignore :cve_nist:`2026-4424`
-  libgcrypt: Fix :cve_nist:`2026-41989` and :cve_nist:`2026-41990`
-  libpcre2: Fix :cve_nist:`2026-86145`, :cve_nist:`2026-89156`, :cve_nist:`2026-89157`,
   :cve_nist:`2026-89158`, :cve_nist:`2026-89160`, :cve_nist:`2026-89161`, :cve_nist:`2026-89162`
   and :cve_nist:`2026-103111`
-  libpng: Fix :cve_nist:`2026-33416`, :cve_nist:`2026-34757` and :cve_nist:`2026-46675`
-  libsolv: Fix :cve_nist:`2026-48863`
-  nasm: Fix :cve_nist:`2026-6067` and :cve_nist:`2026-6068`
-  nfs-utils: Ignore :cve_nist:`2025-12801`
-  openssh: Fix :cve_nist:`2026-73281`, :cve_nist:`2026-73282`, :cve_nist:`2026-73283` and
   :cve_nist:`2026-123158`
-  openssh: Ignore :cve_nist:`2026-55654` and :cve_nist:`2026-55655`
-  openssl: Ignore :cve_nist:`2015-3216`
-  openssl: Fix :cve_nist:`2026-35189`, :cve_nist:`2026-35191`, :cve_nist:`2026-42772`,
   :cve_nist:`2026-54872`, :cve_nist:`2026-54873`, :cve_nist:`2026-54875`, :cve_nist:`2026-72897`,
   :cve_nist:`2026-75804`, :cve_nist:`2026-75805`, :cve_nist:`2026-75806`, :cve_nist:`2026-77696`,
   :cve_nist:`2026-84782` and :cve_nist:`2026-84784`
-  ovmf: Ignore :cve_nist:`2017-5731` and :cve_nist:`2019-14584`
-  perl: Fix :cve_nist:`2026-8376`, :cve_nist:`2026-13221`, :cve_nist:`2026-42496`,
   :cve_nist:`2026-57432` and :cve_nist:`2026-57433`
-  popt: Fix :cve_nist:`2026-18739` and :cve_nist:`2026-18743`
-  ppp: Ignore :cve_nist:`2020-15704`
-  pulseaudio: Ignore :cve_nist:`2020-15710` and :cve_nist:`2020-16123`
-  python3-cryptography: fix :cve_nist:`2026-69247`
-  python3-urllib3: Fix :cve_nist:`2026-44432`, :cve_nist:`2026-97687`, :cve_nist:`2026-97688` and
   :cve_nist:`2026-97689`
-  python3: Fix :cve_nist:`2026-114583` and :cve_nist:`2026-115557`
-  rsync: Fix :cve_nist:`2026-53783`, :cve_nist:`2026-53784`, :cve_nist:`2026-53785`,
   :cve_nist:`2026-53786`, :cve_nist:`2026-53788`, :cve_nist:`2026-53789`, :cve_nist:`2026-53790`,
   :cve_nist:`2026-53791`, :cve_nist:`2026-53792`, :cve_nist:`2026-53793`, :cve_nist:`2026-53794`,
   :cve_nist:`2026-53795`, :cve_nist:`2026-53796`, :cve_nist:`2026-53797`, :cve_nist:`2026-53798`,
   :cve_nist:`2026-53799`, :cve_nist:`2026-53800`, :cve_nist:`2026-53801`, :cve_nist:`2026-53802`,
   :cve_nist:`2026-53803`, :cve_nist:`2026-70452`, :cve_nist:`2026-70453`, :cve_nist:`2026-70454`,
   :cve_nist:`2026-70455`, :cve_nist:`2026-70456`, :cve_nist:`2026-70457`, :cve_nist:`2026-70458`,
   :cve_nist:`2026-70459`, :cve_nist:`2026-70460`, :cve_nist:`2026-70461`, :cve_nist:`2026-70462`,
   :cve_nist:`2026-70463` and :cve_nist:`2026-70464`
-  u-boot: fix :cve_nist:`2026-29009`
-  util-linux(-uuid): Fix :cve_nist:`2026-76642`, :cve_nist:`2026-78408` and :cve_nist:`2026-78410`
-  vim: Fix :cve_nist:`2026-51400` and :cve_nist:`2026-51401`
-  wget: Fix :cve_nist:`2026-15146`
-  xserver-xorg: Ignore :cve_nist:`2026-55999` and :cve_nist:`2026-56000`
-  xz: Fix :cve_nist:`2026-34743`

Fixes in Yocto-6.0.5
~~~~~~~~~~~~~~~~~~~~

bitbake
-------
-  ast: Make PyLibNode support submodules in BBIMPORTS

oecore
------
-  barebox: inherit upstream-stable-release-point
-  barebox: upgrade to 2026.04.2
-  bind: upgrade to 9.20.30
-  bluez5: Abort continuing response on fragmented CT replies
-  bluez5: Fix ABORT response being discarded
-  bluez5: Fix error handling for AVDTP_OPEN cmd
-  bluez5: Fix GET_CONFIGURATION cmd
-  bluez5: Fix u128_to_string skipping data[4]
-  bluez5: Return correct error when SEP is inuse
-  build-appliance-image: Update to wrynose head revisions
-  ca-certificates: Disable compromised CA certificates
-  devtool: standard: fix update-recipe/finish --initial-rev override
-  glib-2.0: upgrade to 2.88.4
-  glibc: stable 2.43 branch updates to 562cd7badd
-  go: upgrade to 1.26.10
-  groff: build less in groff-native
-  gstreamer1.0-plugins-bad: use gtk+3 dependency name
-  gstreamer: skip test_queue:test_leaky_downstream test as it's flakey
-  kernel-fit-image: add FIT_LOADABLE_* variables to do_compile vardeps
-  kernel-fit-image: reference the boot script as "script"
-  libaio: update :term:`SRC_URI`
-  libgcrypt: upgrade to 1.12.4
-  libpcre2: update to release branch hash c084f99ae0
-  libpng: upgrade to 1.6.59
-  linux-yocto/6.18: aufs: refresh to upstream aufs6.18
-  linux-yocto/6.18: update to v6.18.59
-  lttng-modules: upgrade to 2.14.7
-  lttng-tools: upgrade to 2.14.3
-  lttng-ust: upgrade to 2.14.3
-  oeqa/selftest/devtool: cover update-recipe --initial-rev
-  openssl: upgrade to 3.5.9
-  package: no longer modify paths in save_debugsources_info()
-  perl-cross: add patches for perl-5.42.3
-  perl: upgrade to 5.42.3
-  piglit: fix build with Python 3.14.9
-  populate_sdk_ext: Fix locale error handling in SDK
-  pseudo: upgrade to 1.9.12+git
-  python3-certifi: upgrade to 2026.10.19
-  python3-click: depend on python3-shell for shlex
-  python3-pip: patch the vendored python3-certifi
-  python3-pyelftools: add missing runtime dependencies
-  python3: skip test.test_readline.TestHistoryManipulation on musl
-  python3: upgrade to 3.14.10
-  qemuriscv.inc: default to fw_dynamic.elf as QEMU BIOS
-  recipe_sanity: Drop rename overwrite detection
-  rsync: upgrade to 3.5.1
-  scripts/install-buildtools: Update to 6.0.4
-  spdx30_tasks: Fix duplicated revision in Git PURLs
-  spdx_common: In get_patched_src() ensure kernel dir name to be ${BP}
-  spdx_common: modify :term:`UNPACKDIR` instead of :term:`WORKDIR` in get_patched_src()
-  spdx_common: simplify get_patched_src() implementation
-  systemd: add iproute2-devlink runtime dependency to udev
-  systemd: fix mDNS hostname changes
-  tzcode/tzdata: fix upstream version check
-  tzdata/tzcode-native: upgrade to 2026e
-  util-linux(-uuid): upgrade to 2.41.6
-  weston: fix VNC backend build with aml 1.0
-  xz: upgrade to 5.8.4

meta-yocto
----------
-  Fix :term:`LICENSE` file and licensing
-  poky.conf: Bump version for 6.0.5 release
-  yocto-bsps: update to v6.18.59

yocto-docs
----------
-  AGENTS.md: add file
-  AGENTS.md: tell the agent about conventions and standards
-  contributor-guide: Adopt new AI-Assisted Contribution Policy
-  dev-manual/devtool: fix non-patch local file handling docs
-  dev-manual: correct directory name for oe-core wic files
-  docs-wide: convert diagrams that use Nimbus Roman to use Nimbus Sans
-  migration-guide: add release notes for 5.0.21 6.0.4
-  ref-manual/release-process.rst: add textual legend
-  ref-manual/svg/releases.svg: update diagram
-  ref-manual: drop "partition" as a wic kickstart command
-  standards.md: recommend Nimbus Sans instead of Nimbus Roman
-  standards.md: update our admonitions encouraged usage
-  theme_overrides.css: rework admonition colors


Known Issues in Yocto-6.0.5
~~~~~~~~~~~~~~~~~~~~~~~~~~~

- N/A

Contributors to Yocto-6.0.5
~~~~~~~~~~~~~~~~~~~~~~~~~~~


Thanks to the following people who contributed to this release:

-  Adarsh Jagadish Kamini
-  Adrian Freihofer
-  Alexander Kanavin
-  Ankur Tyagi
-  Antonin Godard
-  Ashishkumar Parmar
-  Babanpreet Singh
-  Benjamin Robin
-  Bhavesh R Maheshwari
-  Bruce Ashfield
-  Daniel Turull
-  Darsh Kelaiya
-  Deepak Rathore
-  Deepesh Varatharajan
-  Frieder Schrempf
-  Ghanshyam Banait
-  Harish Sadineni
-  Hemanth Kumar M D
-  Hetvi Thakar
-  Jaipaul Cheernam
-  Jakub Szczudlo (Nokia)
-  Jeroen Hofstee
-  Jinwang Li
-  KAZUYOSHI AKIYAMA (秋山 和慶)
-  Kris Gavvala
-  Lee Chee Yang
-  Lucas Stach
-  Paul Barker
-  Peter Kjellerstedt
-  Peter Marko
-  Peter Tatrai
-  Richard Purdie
-  Robert P. J. Day
-  Roopa Kalmath
-  Ross Burton
-  Sergio Prado
-  Shantanu Majumdar
-  Shuai Zhang
-  Theo Gaige (Schneider Electric)
-  Tim Orling
-  Trevor Woerner
-  Vijay Anusuri
-  Yoann Congal
-  Yogita Urade

Repositories / Downloads for Yocto-6.0.5
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

yocto-docs

-  Repository Location: :yocto_git:`/yocto-docs`
-  Branch: :yocto_git:`wrynose </yocto-docs/log/?h=wrynose>`
-  Tag:  :yocto_git:`yocto-6.0.5 </yocto-docs/log/?h=yocto-6.0.5>`
-  Git Revision: :yocto_git:`a361ccfc75eb853805e5acd4ab32b439f6d0af06 </yocto-docs/commit/?id=a361ccfc75eb853805e5acd4ab32b439f6d0af06>`
-  Release Artefact: yocto-docs-a361ccfc75eb853805e5acd4ab32b439f6d0af06
-  sha: b2eba6096fc161a3d3c949c83c5401770a9917ccc440504dea6cfe3428c45562
-  Download Locations:

   https://downloads.yoctoproject.org/releases/yocto/yocto-6.0.5/yocto-docs-a361ccfc75eb853805e5acd4ab32b439f6d0af06.tar.bz2

   https://mirrors.edge.kernel.org/yocto/yocto/yocto-6.0.5/yocto-docs-a361ccfc75eb853805e5acd4ab32b439f6d0af06.tar.bz2

openembedded-core

-  Repository Location: :oe_git:`/openembedded-core`
-  Branch: :oe_git:`wrynose </openembedded-core/log/?h=wrynose>`
-  Tag:  :oe_git:`yocto-6.0.5 </openembedded-core/log/?h=yocto-6.0.5>`
-  Git Revision: :oe_git:`16a03ed6c2db2fa1d7edac4f288a74958a00eb9f </openembedded-core/commit/?id=16a03ed6c2db2fa1d7edac4f288a74958a00eb9f>`
-  Release Artefact: oecore-16a03ed6c2db2fa1d7edac4f288a74958a00eb9f
-  sha: da6ec2519f24a9569542e53683d8ef8ea322d397b307828fd95d6cbff395b738
-  Download Locations:

   https://downloads.yoctoproject.org/releases/yocto/yocto-6.0.5/oecore-16a03ed6c2db2fa1d7edac4f288a74958a00eb9f.tar.bz2

   https://mirrors.edge.kernel.org/yocto/yocto/yocto-6.0.5/oecore-16a03ed6c2db2fa1d7edac4f288a74958a00eb9f.tar.bz2

meta-yocto

-  Repository Location: :yocto_git:`/meta-yocto`
-  Branch: :yocto_git:`wrynose </meta-yocto/log/?h=wrynose>`
-  Tag:  :yocto_git:`yocto-6.0.5 </meta-yocto/log/?h=yocto-6.0.5>`
-  Git Revision: :yocto_git:`e941c69844c28fc40c4f149251f7281207525abe </meta-yocto/commit/?id=e941c69844c28fc40c4f149251f7281207525abe>`
-  Release Artefact: meta-yocto-e941c69844c28fc40c4f149251f7281207525abe
-  sha: 25d91edab30fbb62adf4d12fc53fdd5752821cebd0d59495f29c3080463bf29b
-  Download Locations:

   https://downloads.yoctoproject.org/releases/yocto/yocto-6.0.5/meta-yocto-e941c69844c28fc40c4f149251f7281207525abe.tar.bz2

   https://mirrors.edge.kernel.org/yocto/yocto/yocto-6.0.5/meta-yocto-e941c69844c28fc40c4f149251f7281207525abe.tar.bz2

bitbake

-  Repository Location: :oe_git:`/bitbake`
-  Branch: :oe_git:`2.18 </bitbake/log/?h=2.18>`
-  Tag:  :oe_git:`yocto-6.0.5 </bitbake/log/?h=yocto-6.0.5>`
-  Git Revision: :oe_git:`6e260eb6ab1631607ea414d9ff8ede1155faa5d9 </bitbake/commit/?id=6e260eb6ab1631607ea414d9ff8ede1155faa5d9>`
-  Release Artefact: bitbake-6e260eb6ab1631607ea414d9ff8ede1155faa5d9
-  sha: 68487a19ca53f4ddca6d84380301ebce19ffc14d2d1cdb63873329f42893f81a
-  Download Locations:

   https://downloads.yoctoproject.org/releases/yocto/yocto-6.0.5/bitbake-6e260eb6ab1631607ea414d9ff8ede1155faa5d9.tar.bz2

   https://mirrors.edge.kernel.org/yocto/yocto/yocto-6.0.5/bitbake-6e260eb6ab1631607ea414d9ff8ede1155faa5d9.tar.bz2

