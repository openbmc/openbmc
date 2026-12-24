SUMMARY = "Recipe with a fixed delay task"
DESCRIPTION = "Contains a delay task to be used to for testing."
LICENSE = "MIT"

INHIBIT_DEFAULT_DEPS = True
EXCLUDE_FROM_WORLD = True

do_delay() {
	sleep 5
}
do_delay[nostamp] = True
addtask delay