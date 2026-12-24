require pstack.inc

SRC_URI = "git://github.com/peadar/pstack.git;branch=master;protocol=https;tag=v${PV} \
           file://0001-reader.h-include-cstdint-for-uintmax_t-intmax_t.patch \
          "
SRCREV = "fafef5aaa5986db7c131bf4ba5241f9652c55d99"

UPSTREAM_CHECK_GITTAGREGEX = "v(?P<pver>\d+(\.\d+)+)"
