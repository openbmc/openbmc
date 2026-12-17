.. SPDX-License-Identifier: CC-BY-SA-2.0-UK

Release notes for Yocto-6.1.1 (Blacksail)
-----------------------------------------

Security Fixes in Yocto-6.1.1
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

-  alsa-lib: Fix :cve_nist:`2026-90781`
-  bind: Fix :cve_nist:`2026-19630`, :cve_nist:`2026-94300`, :cve_nist:`2026-96888` and
   :cve_nist:`2026-97313`
-  bison: Fix :cve_nist:`2026-56390`
-  boost: Fix :cve_nist:`2023-34399`
-  cups: Fix :cve_nist:`2025-55480`, :cve_nist:`2026-61702`, :cve_nist:`2026-87875`,
   :cve_nist:`2026-87876`, :cve_nist:`2026-55453`, :cve_nist:`2026-55467` and
   :cve_nist:`2026-105326`
-  curl: fix :cve_nist:`2026-92388` and :cve_nist:`2026-92389`
-  expat: Fix :cve_nist:`2026-77214` and :cve_nist:`2026-102633`
-  gcc: Fix for :cve_nist:`2026-102010`
-  glibc: Fix :cve_nist:`2026-8674`, :cve_nist:`2026-18374`, :cve_nist:`2026-86805`,
   :cve_nist:`2026-89092`, :cve_nist:`2026-95818` and :cve_nist:`2026-97399`
-  go: Fix :cve_nist:`2026-56857`, :cve_nist:`2026-56866`, :cve_nist:`2026-78659`,
   :cve_nist:`2026-78660`, :cve_nist:`2026-78663`, :cve_nist:`2026-78667`, :cve_nist:`2026-78669`,
   :cve_nist:`2026-94439`, :cve_nist:`2026-94440`, :cve_nist:`2026-94444`, :cve_nist:`2026-94447`,
   :cve_nist:`2026-94448`, :cve_nist:`2026-97030`, :cve_nist:`2026-97031`, :cve_nist:`2026-97032`
   and :cve_nist:`2026-111943`
-  libpng: Fix :cve_nist:`2026-46675`
-  nasm: Fix :cve_nist:`2026-6067`
-  openssh: Fix :cve_nist:`2026-123158`
-  popt: Fix :cve_nist:`2026-18739` and :cve_nist:`2026-18743`
-  python3-mako: Fix :cve_nist:`2026-102991`
-  python3: Fix :cve_nist:`2026-114583` and :cve_nist:`2026-115557`

Fixes in Yocto-6.1.1
~~~~~~~~~~~~~~~~~~~~

bitbake
-------
-  server/process: Fix lock owner prefix check during shutdown

oecore
------
-  README: Add blacksail subject-prefix to git-send-email suggestion
-  archiver.bbclass: fix format string argument mismatch in fatal message
-  b4-config: add send-prefixes for blacksail
-  barebox: inherit upstream-stable-release-point
-  bind: upgrade to 9.20.30
-  bluez5: fix obexd/pbap u128_to_string skipping data[4]
-  build-appliance-image: Update to blacksail head revisions
-  ca-certificates: Disable compromised CA certificates
-  cups: upgrade to 2.4.20
-  devtool: ide-sdk: honor XDG_DATA_HOME for the CMake kits
-  elfutils: fix handling of DWARF5 compilation units
-  erofs-utils: Make reproducible for different :term:`BUILD_ARCH`
-  glibc: stable 2.44 branch updates to 34106fee69
-  go: skip internal/cgrouptest when cpu.max is not available
-  go: upgrade to 1.27.3
-  gstreamer1.0-plugins-bad: use gtk+3 dependency name
-  insane: fix unimplemented-ptest error handling
-  kea: Upgrade to 3.2.1
-  kernel-fit-image: add FIT_LOADABLE_* variables to do_compile vardeps
-  lib/oe/recipeutils: honor stable_upgrade for :term:`UPSTREAM_CHECK_COMMITS` recipes
-  libfyaml: Detect the need for libatomic at configure time
-  libfyaml: Link with libatomic on targets lacking 64-bit atomics
-  libical: upgrade to 4.0.7
-  libpcre2: Remove testoutput3C file
-  libpcre2: upgrade to 10.49
-  libpcre2-ptest: add testoutput3C for locale variant
-  libpng: upgrade to 1.6.59
-  linux-yocto/6.18: aufs: refresh to upstream aufs6.18
-  linux-yocto/6.18: update to v6.18.59
-  linux-yocto/7.2: aufs: refresh to upstream aufs7.2
-  linux-yocto/7.2: update to v7.2.13
-  linux-yocto/7.2: yaffs2: backport upstream fixes and restore remount handling
-  lttng-tools: skip kernel cases when kernel tests are disabled
-  oe-selftest: devtool: do not add ide-sdk test kits to the user's CMake kits
-  oe-selftest: devtool: retry lldb batch on handshake timeout
-  oe.patch: fix Git note identity in commitIgnored
-  oe/reproducible: exclude __CACHED_SOURCE_DATE_EPOCH from task hash
-  opensbi: Fix build with clang 23
-  opkg: take the default architecture from the target CPU
-  opkg: update Upstream-Status for a merged patch
-  packagegroup-core-tools-testapps: Ignore gst-examples for rv32
-  perlcross: Upgrade 1.6.4 -> 1.6.5
-  perlcross: drop redundant LDFLAGS-when-linking-libperl patch
-  piglit: Fix build with glibc 2.43+ and clang
-  piglit: fix build with Python 3.14.9
-  populate_sdk_ext: Fix locale error handling in SDK
-  pseudo: Upgrade to 1.9.12+git (e627b0dcb6...)
-  python3: Fix build arch reproducibility issues
-  python3: ptest: skip flaky test_shutdown_no_wait_max_tasks_gh119592
-  python3: skip test.test_readline.TestHistoryManipulation on musl
-  python3: upgrade to 3.14.10
-  python3-babel: Add python3-zoneinfo to :term:`RDEPENDS`
-  python3-certifi: upgrade to 2026.10.19
-  python3-click: depend on python3-shell for shlex
-  python3-hypothesis: upgrade to 6.168.3
-  python3-mako: upgrade to 1.4.3
-  python3-numpy: call libm for ceil/floor/trunc on riscv64
-  python3-pip: upgrade to 26.2.2
-  python3-pyelftools: add missing runtime dependencies
-  python3-pytz: upgrade to 2026.4
-  python3-sphinx: Add python3-compile to :term:`RDEPENDS`
-  python3-sphinxcontrib-applehelp: Add missing runtime dependencies
-  python3targetconfig: Do not add the current directory to PYTHONPATH
-  recipes-support/gnutls: disable slow tests for RISCV64
-  rust-common: Use 64-bit time_t libc layouts for riscv32 musl
-  scripts/install-buildtools: Update default to 6.1
-  spdx_common: fix source inclusion with externalsrc
-  sqlite3: Fix host include path leaking in with readline/editline
-  sstatesig: write locked-sigs.inc atomically
-  strace: skip qual_fault-syscall.test on riscv64
-  stress-ng: Inherit pkgconfig
-  systemd: add iproute2-devlink runtime dependency to udev
-  systemd: create the clock group for udev
-  systemd: merge group members from /etc/group and nss-systemd
-  tcl, tcl8: set override-specific ptest skips in SKIPPED_TESTS
-  tcl, tcl8: skip binary-40.3 on RISC-V
-  tcl: skip timing-sensitive clock tests
-  tzdata/tzcode-native: upgrade to 2026e
-  util-linux: update flock test patch Upstream-Status to Backport

meta-yocto
----------
-  Fix :term:`LICENSE` file and licensing
-  poky.conf: Bump version for 6.1.1 release
-  yocto-bsps: update to v6.18.59
-  yocto-bsps: update to v7.2.13

yocto-docs
----------
-  AGENTS.md: add file
-  AGENTS.md: tell the agent about conventions and standards
-  contributor-guide: Adopt new AI-Assisted Contribution Policy
-  dev-manual/devtool: add diagrams for the ide-sdk workflow and architecture
-  dev-manual/devtool: convert add/modify/upgrade flow diagrams to Mermaid
-  dev-manual/devtool: fix non-patch local file handling docs
-  dev-manual/devtool: update devtool ide-sdk section for recent features
-  dev-manual: correct directory name for oe-core wic files
-  dev-manual: indent a list continuation so the code block ends
-  dev-manual: update pre-release recipes section, drop ref to "irssi"
-  dev-manual: update recommendations for build system
-  docs-wide: convert diagrams that use Nimbus Roman to use Nimbus Sans
-  docs-wide: recommend a minimum of 16 CPU cores
-  governance: Add start of project history and leadership sections
-  migration-guide: add release notes for 5.0.21 6.0.4
-  migration-guides/release-notes-6.1.rst: add latest changes
-  migration-guides/release-notes-6.1.rst: add recipe upgrades
-  migration-guides/release-notes-6.1.rst: update contributors
-  migration-guides/release-notes-6.1.rst: add CVE fixes
-  ref-manual/faq: Add entry about emails on patch merging
-  ref-manual/faq: Add entry about github pull requests
-  ref-manual/release-process.rst: add textual legend
-  ref-manual/svg/releases.svg: update diagram
-  ref-manual: drop "partition" as a wic kickstart command
-  release-notes-6.1: update Downloads section
-  standards.md: recommend Nimbus Sans instead of Nimbus Roman
-  standards.md: update our admonitions encouraged usage
-  theme_overrides.css: rework admonition colors

Known Issues in Yocto-6.1.1
~~~~~~~~~~~~~~~~~~~~~~~~~~~

- N/A

Contributors to Yocto-6.1.1
~~~~~~~~~~~~~~~~~~~~~~~~~~~


Thanks to the following people who contributed to this release:

-  Adarsh Jagadish Kamini
-  Adrian Freihofer
-  Ankur Tyagi
-  Antonin Godard
-  Bhavikkumar Girishbhai Ronvelia
-  Bruce Ashfield
-  Daniel Turull
-  Darsh Kelaiya
-  Francesco Valla
-  Frieder Schrempf
-  Hemanth Kumar M D
-  Jaipaul Cheernam
-  Jinwang Li
-  João Marcos Costa
-  Khem Raj
-  Kris Gavvala
-  Lee Chee Yang
-  Luca Boccassi
-  Lucas Stach
-  Martin Hundebøll
-  Mathieu Dubois-Briand
-  Maxin John
-  OOHehir
-  Owen O'Hehir
-  Paul Barker
-  Peter Kjellerstedt
-  Peter Marko
-  Pratik Farkase
-  Reda Maher
-  Ricardo Salveti
-  Richard Purdie
-  Robert P. J. Day
-  Ross Burton
-  Roy Cohen
-  Shantanu Majumdar
-  Sunil Dora
-  Theo Gaige (Schneider Electric)
-  Trevor Woerner
-  Yoann Congal
-  Yogita Urade

Repositories / Downloads for Yocto-6.1.1
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

yocto-docs

-  Repository Location: :yocto_git:`/yocto-docs`
-  Branch: :yocto_git:`blacksail </yocto-docs/log/?h=blacksail>`
-  Tag:  :yocto_git:`yocto-6.1.1 </yocto-docs/log/?h=yocto-6.1.1>`
-  Git Revision: :yocto_git:`28a708ecb3c2ce1669094f9f4c1bdcbc28438bcc </yocto-docs/commit/?id=28a708ecb3c2ce1669094f9f4c1bdcbc28438bcc>`
-  Release Artefact: yocto-docs-28a708ecb3c2ce1669094f9f4c1bdcbc28438bcc
-  sha: 193cdf17390a86e2fa958a30ad7c22b76d7106a1c7c71d0896b0de4ff797903b
-  Download Locations:
   https://downloads.yoctoproject.org/releases/yocto/yocto-6.1.1/yocto-docs-28a708ecb3c2ce1669094f9f4c1bdcbc28438bcc.tar.bz2
   https://mirrors.edge.kernel.org/yocto/yocto/yocto-6.1.1/yocto-docs-28a708ecb3c2ce1669094f9f4c1bdcbc28438bcc.tar.bz2

openembedded-core

-  Repository Location: :oe_git:`/openembedded-core`
-  Branch: :oe_git:`blacksail </openembedded-core/log/?h=blacksail>`
-  Tag:  :oe_git:`yocto-6.1.1 </openembedded-core/log/?h=yocto-6.1.1>`
-  Git Revision: :oe_git:`5b458838c126051c884c8cb5225c7265d1483ea6 </openembedded-core/commit/?id=5b458838c126051c884c8cb5225c7265d1483ea6>`
-  Release Artefact: oecore-5b458838c126051c884c8cb5225c7265d1483ea6
-  sha: 2a0337e5cf600797a13a0c65fdac60fba13f3ac4079b638505b7e7669033fb3a
-  Download Locations:
   https://downloads.yoctoproject.org/releases/yocto/yocto-6.1.1/oecore-5b458838c126051c884c8cb5225c7265d1483ea6.tar.bz2
   https://mirrors.edge.kernel.org/yocto/yocto/yocto-6.1.1/oecore-5b458838c126051c884c8cb5225c7265d1483ea6.tar.bz2

meta-yocto

-  Repository Location: :yocto_git:`/meta-yocto`
-  Branch: :yocto_git:`blacksail </meta-yocto/log/?h=blacksail>`
-  Tag:  :yocto_git:`yocto-6.1.1 </meta-yocto/log/?h=yocto-6.1.1>`
-  Git Revision: :yocto_git:`c5b4882e75c926e44e141efcdb7e3f75945389ab </meta-yocto/commit/?id=c5b4882e75c926e44e141efcdb7e3f75945389ab>`
-  Release Artefact: meta-yocto-c5b4882e75c926e44e141efcdb7e3f75945389ab
-  sha: dfdd94054c4163fcdffe1fd039c3a1209ce513321f3be947373d547b4266e591
-  Download Locations:
   https://downloads.yoctoproject.org/releases/yocto/yocto-6.1.1/meta-yocto-c5b4882e75c926e44e141efcdb7e3f75945389ab.tar.bz2
   https://mirrors.edge.kernel.org/yocto/yocto/yocto-6.1.1/meta-yocto-c5b4882e75c926e44e141efcdb7e3f75945389ab.tar.bz2

bitbake

-  Repository Location: :oe_git:`/bitbake`
-  Branch: :oe_git:`2.20 </bitbake/log/?h=2.20>`
-  Tag:  :oe_git:`yocto-6.1.1 </bitbake/log/?h=yocto-6.1.1>`
-  Git Revision: :oe_git:`7f7ae8cd58993a389adbd130b07ea5de8415d2f9 </bitbake/commit/?id=7f7ae8cd58993a389adbd130b07ea5de8415d2f9>`
-  Release Artefact: bitbake-7f7ae8cd58993a389adbd130b07ea5de8415d2f9
-  sha: d750c26845ced45de63226192302d18d97f27028cefbe1a59b0c62b8088cc531
-  Download Locations:
   https://downloads.yoctoproject.org/releases/yocto/yocto-6.1.1/bitbake-7f7ae8cd58993a389adbd130b07ea5de8415d2f9.tar.bz2
   https://mirrors.edge.kernel.org/yocto/yocto/yocto-6.1.1/bitbake-7f7ae8cd58993a389adbd130b07ea5de8415d2f9.tar.bz2

