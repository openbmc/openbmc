SUMMARY = "Vector similarity search for PostgreSQL"
DESCRIPTION = "pgvector adds a vector data type to PostgreSQL with exact \
and approximate nearest neighbour search (HNSW and IVFFlat indexes) over \
L2, inner product, cosine, L1, Hamming and Jaccard distance."
HOMEPAGE = "https://github.com/pgvector/pgvector"
BUGTRACKER = "https://github.com/pgvector/pgvector/issues"
LICENSE = "PostgreSQL"
LIC_FILES_CHKSUM = "file://LICENSE;md5=6bedd2a758e5e1613ecc4d7260725267"

SRC_URI = "git://github.com/pgvector/pgvector.git;protocol=https;branch=master;tag=v${PV}"
SRCREV = "f37c13f68b57d2c3472b2214fbcff699d6d34876"

inherit pgxs

EXTRA_OEMAKE += "OPTFLAGS="
