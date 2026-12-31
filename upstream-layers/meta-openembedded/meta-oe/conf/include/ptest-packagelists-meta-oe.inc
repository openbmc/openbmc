#
# Lists of the ptest in meta-oe, sorted into two sets by the time they take
# Please keep these sorted in alphabetical order
#
# A first pass at getting all meta-oe recipes which inherit ptest
# meta_oe_ptest_recipes=$(bitbake-layers show-recipes --recipes-only --layer meta-oe --inherits ptest --bare | tr '\n' ' ' | pcregrep -o1 '^NOTE:.+===(.+)$')
#
# ptests which take less than ~30s each
PTESTS_FAST_META_OE = "\
    asio \
    audiofile \
    bitwise \
    botan \
    canvenient \
    cjson \
    cli11 \
    cmocka \
    conserver \
    cunit \
    ${@bb.utils.contains('DISTRO_FEATURES', 'systemd', 'dbus-broker', '', d)} \
    double-conversion \
    duktape \
    exiv2 \
    freerdp3 \
    fuse3 \
    function2 \
    fwupd \
    gcab \
    googletest \
    hiredis \
    hunspell \
    hypopg \
    imagemagick \
    inotify-tools \
    ip4r \
    jemalloc \
    jq \
    lcms \
    leveldb \
    libcereal \
    libdbi-perl \
    libgpiod \
    libjcat \
    libio-pty-perl \
    libmanette \
    libpcre \
    libplist \
    librelp \
    libssh \
    libteam \
    libtinyxml2 \
    libxml++-5.0 \
    libyang \
    lmdb \
    magic-enum \
    mbedtls \
    memtool \
    microsoft-gsl \
    minicoredumper \
    minizip-ng \
    neon \
    nlohmann-json \
    nodejs \
    onig \
    openjpeg \
    oprofile \
    pegtl \
    pg-cron \
    pg-ivm \
    pg-wait-sampling \
    plpgsql-check \
    protobuf \
    pv \
    sdbus-c++ \
    tomlplusplus \
    uriparser \
    utf8proc \
    uthash \
    xdg-dbus-proxy \
    xmlsec1 \
    ${@bb.utils.contains('DISTRO_FEATURES', 'pam x11', 'xrdp', '', d)} \
    zeromq \
"
PTESTS_FAST_META_OE:append:x86 = " mcelog"
PTESTS_FAST_META_OE:append:x86-64 = " mcelog"

PTESTS_FAST_META_OE:remove:libc-musl = "jemalloc minicoredumper oprofile"
PTESTS_FAST_META_OE:remove:riscv64 = "nodejs oprofile"
# botan needs go
PTESTS_FAST_META_OE:remove:riscv32 = "botan nodejs oprofile"

PTESTS_SLOW_META_OE = "\
    bit7z \
    c-ares \
    canopenterm \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'freerdp', '', d)} \
    fftw \
    jsoncpp \
    lapack \
    libusb-compat \
    mariadb \
    pg-hint-plan \
    pg-repack \
    postgresql \
    postgresql-hll \
    re2 \
    rocksdb \
    tbb \
    ${@bb.utils.contains('PREFERRED_PROVIDER_coreutils', 'uutils-coreutils', 'uutils-coreutils', '', d)} \
    whisper-cpp \
"
PTESTS_SLOW_META_OE:append:x86 = " kernel-selftest"
PTESTS_SLOW_META_OE:append:x86-64 = " kernel-selftest"
PTESTS_SLOW_META_OE:remove:libc-musl = "kernel-selftest"

PTESTS_PROBLEMS_META_OE = "\
    keyutils \
    ostree \
    poco \
    psqlodbc \
    rsyslog \
"
PTESTS_PROBLEMS_META_OE:append:libc-musl = " jemalloc minicoredumper oprofile"
