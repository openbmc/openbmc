# Default console to use if there is only one host.
OBMC_CONSOLE_HOST_TTY:fb-compute = "ttyS2"

# FBOSS platforms use ttyS1
OBMC_CONSOLE_HOST_TTY:fb-fboss = "ttyS1"

# TTYs that are reserved for non-console purposes.
OBMC_CONSOLE_TTY_SKIP = "4"

# Calculate the TTY assignments for the hosts.
def fb_get_consoles(d):
    hosts = len(d.getVar('OBMC_HOST_INSTANCES', True).split())

    if hosts <= 1:
        obmc_console_host_tty = d.getVar('OBMC_CONSOLE_HOST_TTY', True)
        if not obmc_console_host_tty:
            bbfatal("OBMC_CONSOLE_HOST_TTY is not set")
        return obmc_console_host_tty

    skipped = \
        [ int(i) for i in d.getVar('OBMC_CONSOLE_TTY_SKIP', True).split() ]
    consoles = \
        [ f"ttyS{i}" for i in sorted(set(range(0,16)).difference(skipped)) ]

    return " ".join(consoles[:hosts])
fb_get_consoles[vardeps] += "OBMC_HOST_INSTANCES OBMC_CONSOLE_HOST_TTY OBMC_CONSOLE_TTY_SKIP"

OBMC_CONSOLE_TTYS = "${@fb_get_consoles(d)}"
OBMC_CONSOLE_TTYS:fb-nohost = ""
OBMC_CONSOLE_TTYS[vardeps] += "fb_get_consoles"

# By default the NIC console names are offset by +1 from the instance number
# (e.g. instance "0" -> ctrlcpnic1, instance "3" -> ctrlcpnic4). Set this to
# "1" to keep the board numbering instead, so the console name matches the
# physical NIC number (e.g. instance "3" -> ctrlcpnic3).
OBMC_CONSOLE_NIC_KEEP_NUMBERING ?= "0"

# Calculate the TTY assignments for the NICs.
def fb_get_consoles_nic(d):
    nic_instances = d.getVar('OBMC_NIC_INSTANCES', True)
    if not nic_instances:
        return ""

    keep_numbering = d.getVar('OBMC_CONSOLE_NIC_KEEP_NUMBERING', True) == "1"
    offset = 0 if keep_numbering else 1

    consoles = \
        [ f"ctrlcpnic{int(i) + offset}" for i in nic_instances.split()]

    return " ".join(consoles)
fb_get_consoles_nic[vardeps] += \
    "OBMC_NIC_INSTANCES OBMC_CONSOLE_NIC_KEEP_NUMBERING"

OBMC_CONSOLE_TTYS_NIC = "${@fb_get_consoles_nic(d)}"
OBMC_CONSOLE_TTYS_NIC[vardeps] += "fb_get_consoles_nic"
