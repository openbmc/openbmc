/*
 * Memory layout for running picolibc hello-world on the 32-bit qemuarm
 * MACHINE (QEMU "virt" board, Cortex-A15). Upstream's hello-world/arm.ld
 * targets Cortex-M boards (flash at 0x0, RAM at 0x20000000); on "virt"
 * 0x20000000 is PCIe MMIO, so writing .data there aborts. RAM on "virt"
 * starts at 0x40000000.
 *
 * AI-generated with Claude Code.
 *
 * SPDX-License-Identifier: MIT
 */
__flash =      0x40000000;
__flash_size = 0x00400000;
__ram =        0x40400000;
__ram_size   = 0x00200000;
__stack_size = 8k;

INCLUDE picolibc.ld
