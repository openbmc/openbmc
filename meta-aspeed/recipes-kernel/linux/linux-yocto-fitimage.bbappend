FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"

SRC_URI += " \
    file://rsa_oem_fitimage_key.key;sha256sum=25d7b16c4d7c4999e592d7e45db1563e439c3b9672b189ddae86d624936a688c \
    file://rsa_oem_fitimage_key.crt;sha256sum=83bbaab39dfb4e2badb2a40c6796975cb796d937ed44eecfb4d3107166a33abc \
"