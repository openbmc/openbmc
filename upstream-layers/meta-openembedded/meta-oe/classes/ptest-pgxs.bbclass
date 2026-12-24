#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

# Class for running the pg_regress tests of PostgreSQL extensions built
# with PGXS as ptest
#
# The tests run against a temporary server, always in the database
# contrib_regression: --temp-instance, --temp-config and --dbname in the
# extension's REGRESS_OPTS are replaced. An extension whose expected
# output names its own database, or needs other server settings, sets
# them in PTEST_PGXS_CONF (pg-cron sets cron.database_name this way).

inherit pgxs ptest

PTEST_PGXS_CONF ?= ""
PTEST_PGXS_CONF[doc] = "Extra postgresql.conf lines for the test server, separated by \\n."
PTEST_PGXS_DIR ?= "."
PTEST_PGXS_DIR[doc] = "Directory, relative to ${S}, whose Makefile lists the regression tests."

do_install_ptest() {
	cat > ${T}/ptest-pgxs.mk << 'EOF'
ptest-pgxs-vars:
	@echo "REGRESS=$(REGRESS)"
	@echo "REGRESS_OPTS=$(EXTRA_REGRESS_OPTS) $(REGRESS_OPTS)"
EOF
	vars=$(oe_runmake -s -C ${B}/${PTEST_PGXS_DIR} -f Makefile -f ${T}/ptest-pgxs.mk ptest-pgxs-vars)
	regress=$(echo "$vars" | sed -n 's/^REGRESS=//p')
	conf=""
	opts=""
	inputdir=.
	expecteddir=.
	outputdir=.
	schedules=""
	# REGRESS_OPTS is split on whitespace, so an option whose value
	# contains spaces or quotes is not supported
	prev=""
	for o in $(echo "$vars" | sed -n 's/^REGRESS_OPTS=//p'); do
		if [ -n "$prev" ]; then
			o="$prev=$o"
			prev=""
		fi
		case "$o" in
		--temp-config|--temp-instance|--dbname|--inputdir|--expecteddir|--outputdir|--schedule)
			prev="$o"
			;;
		--temp-config=*) conf=$(basename "${o#--temp-config=}") ;;
		--temp-instance=*|--dbname=*) ;;
		--inputdir=*) inputdir="${o#--inputdir=}"; opts="$opts $o" ;;
		--expecteddir=*) expecteddir="${o#--expecteddir=}"; opts="$opts $o" ;;
		--outputdir=*) outputdir="${o#--outputdir=}"; opts="$opts $o" ;;
		--schedule=*)
			schedules="$schedules ${o#--schedule=}"
			opts="$opts --schedule=$(basename "${o#--schedule=}")"
			;;
		*) opts="$opts $o" ;;
		esac
	done

	install -d ${D}${PTEST_PATH}/tests/$inputdir
	for d in sql expected input output data; do
		if [ -d ${S}/${PTEST_PGXS_DIR}/$inputdir/$d ]; then
			cp -r ${S}/${PTEST_PGXS_DIR}/$inputdir/$d ${D}${PTEST_PATH}/tests/$inputdir/
		fi
	done
	if [ "$expecteddir" != "$inputdir" ] && [ -d ${S}/${PTEST_PGXS_DIR}/$expecteddir/expected ]; then
		install -d ${D}${PTEST_PATH}/tests/$expecteddir
		cp -r ${S}/${PTEST_PGXS_DIR}/$expecteddir/expected ${D}${PTEST_PATH}/tests/$expecteddir/
	fi
	for s in $schedules; do
		install -m 0644 ${S}/${PTEST_PGXS_DIR}/$s ${D}${PTEST_PATH}/tests/
	done

	: > ${D}${PTEST_PATH}/tests/ptest.conf
	if [ -n "$conf" ] && [ -f ${S}/${PTEST_PGXS_DIR}/$conf ]; then
		cat ${S}/${PTEST_PGXS_DIR}/$conf >> ${D}${PTEST_PATH}/tests/ptest.conf
	fi
	if [ -n "${PTEST_PGXS_CONF}" ]; then
		printf '%b\n' "${PTEST_PGXS_CONF}" >> ${D}${PTEST_PATH}/tests/ptest.conf
	fi

	printf 'REGRESS="%s"\nREGRESS_OPTS="%s"\nOUTPUTDIR="%s"\nPGBIN="%s"\nPG_REGRESS="%s"\n' \
		"$regress" "$opts" "$outputdir" "${bindir}" \
		"${libdir}/postgresql/pgxs/src/test/regress/pg_regress" \
		> ${D}${PTEST_PATH}/ptest-pgxs.vars

	if [ ! -f "${UNPACKDIR}/run-ptest" ]; then
		cat > ${D}${PTEST_PATH}/run-ptest << 'EOF'
#!/bin/sh

PTEST_PATH=$(dirname "$(readlink -f "$0")")
. "$PTEST_PATH/ptest-pgxs.vars"
NAME=$(basename "$(dirname "$PTEST_PATH")")

WORK=$(mktemp -d /tmp/ptest-pgxs.XXXXXX)
cp -r "$PTEST_PATH/tests/." "$WORK/"
chown -R postgres:postgres "$WORK"

LOG="$WORK/pg_regress.log"
{ su postgres -c "cd $WORK && $PG_REGRESS \
      --temp-instance=$WORK/tmp_check --temp-config=$WORK/ptest.conf \
      --bindir=$PGBIN --dbname=contrib_regression --encoding=UTF8 \
      $REGRESS_OPTS $REGRESS" 2>&1; echo $? > "$WORK/rc"; } |
    tee "$LOG" |
    sed -n -e 's/^ok [0-9]* *[-+] *\([^ ]*\).*/PASS: \1/p' \
           -e 's/^not ok [0-9]* *[-+] *\([^ ]*\).*/FAIL: \1/p'
RC=$(cat "$WORK/rc" 2>/dev/null)
[ -n "$RC" ] || RC=2

if [ "$RC" -ne 0 ]; then
    if [ "$RC" -ne 1 ] || ! grep -q '^\(not \)\{0,1\}ok [0-9]' "$LOG"; then
        echo "FAIL: $NAME"
        cat "$LOG"
        echo
    fi
    [ -f "$WORK/$OUTPUTDIR/regression.diffs" ] && cat "$WORK/$OUTPUTDIR/regression.diffs"
fi
rm -rf "$WORK"
[ "$RC" -eq 0 ]
EOF
		chmod 0755 ${D}${PTEST_PATH}/run-ptest
	fi
}

RDEPENDS:${PN}-ptest += "postgresql postgresql-client postgresql-regress"
