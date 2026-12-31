/* SPDX-License-Identifier: MIT */
/* Upstream has no tests: check the API and, on a vcan interface, send/receive */

#include <CANvenient.h>
#include <linux/can/raw.h>
#include <net/if.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

#define BAD_INDEX 100000

static int failures;

static void check(const char *name, int ok)
{
    printf("%s: %s\n", ok ? "PASS" : "FAIL", name);
    if (!ok)
        failures++;
}

static int has_error(const char *expected)
{
    char reason[256] = "";

    can_get_error(reason, sizeof(reason));
    return strstr(reason, expected) != NULL;
}

static int find_index(const char *ifname)
{
    char name[256];

    for (int i = 0; i < 256; i++)
        if (can_get_name(i, name, sizeof(name)) == 0 && strcmp(name, ifname) == 0)
            return i;
    return -1;
}

static int open_peer(const char *ifname)
{
    struct sockaddr_can addr = { .can_family = AF_CAN };
    struct timeval tv = { .tv_sec = 5 };
    int fd = socket(PF_CAN, SOCK_RAW, CAN_RAW);

    if (fd < 0)
        return -1;
    addr.can_ifindex = if_nametoindex(ifname);
    setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    if (bind(fd, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        close(fd);
        return -1;
    }
    return fd;
}

static int same_frame(const struct can_frame *a, const struct can_frame *b)
{
    return a->can_id == b->can_id && a->can_dlc == b->can_dlc &&
           memcmp(a->data, b->data, a->can_dlc) == 0;
}

static void test_api(void)
{
    struct can_frame frame = { 0 };
    enum can_baudrate baud;
    char name[16];
    u64 timestamp;

    check("open_bad_index", can_open(BAD_INDEX, CAN_BAUD_1M) == -1 && has_error("out-of-range"));
    check("open_negative_index", can_open(-1, CAN_BAUD_1M) == -1 && has_error("out-of-range"));
    check("send_bad_index", can_send(BAD_INDEX, &frame) == -1);
    check("recv_bad_index", can_recv(BAD_INDEX, &frame, &timestamp) == -1);
    check("update_bad_index", can_update(BAD_INDEX) == -1);
    check("open_unused_index", can_open(0, CAN_BAUD_1M) == -1 && has_error("No CAN interface"));
    check("get_name_unused_index", can_get_name(0, name, sizeof(name)) == -1 && has_error("not set"));
    check("get_baudrate_null", can_get_baudrate(0, NULL) == -1 && has_error("NULL"));
    check("set_baudrate_invalid", can_set_baudrate(0, (enum can_baudrate)(CAN_BAUD_5K + 1)) == -1 &&
                                  has_error("Invalid baudrate"));
    check("get_baudrate_default", can_get_baudrate(0, &baud) == 0 && baud == CAN_BAUD_1M);
    check("find_interfaces", can_find_interfaces() == 0);
}

static void test_loopback(const char *ifname)
{
    struct can_frame tx = { .can_id = 0x123, .can_dlc = 4, .data = { 0xde, 0xad, 0xbe, 0xef } };
    struct can_frame rx = { 0 };
    enum can_baudrate baud;
    u64 timestamp = 0;
    int index, peer, ret = -1;

    if (if_nametoindex(ifname) == 0) {
        printf("SKIP: loopback (no vcan support in the kernel)\n");
        return;
    }

    index = find_index(ifname);
    check("find_vcan", index >= 0);
    if (index < 0)
        return;

    peer = open_peer(ifname);
    check("open", peer >= 0 && can_open(index, CAN_BAUD_500K) == 0);
    check("get_baudrate", can_get_baudrate(index, &baud) == 0 && baud == CAN_BAUD_500K);
    check("update", can_update(index) == 0);
    check("recv_timeout", can_recv(index, &rx, &timestamp) == -1 && has_error("timeout"));
    check("send", can_send(index, &tx) == 0 && read(peer, &rx, sizeof(rx)) == sizeof(rx) &&
                  same_frame(&tx, &rx));

    memset(&rx, 0, sizeof(rx));
    tx.can_id = 0x321;
    if (write(peer, &tx, sizeof(tx)) == sizeof(tx))
        for (int i = 0; i < 1000 && ret != 0; i++)
            ret = can_recv(index, &rx, &timestamp);
    check("recv", ret == 0 && same_frame(&tx, &rx) && timestamp != 0);

    close(peer);
    can_release_interfaces();
    check("release", find_index(ifname) == -1);
}

int main(int argc, char **argv)
{
    test_api();
    test_loopback(argc > 1 ? argv[1] : "vcan0");
    return failures != 0;
}
