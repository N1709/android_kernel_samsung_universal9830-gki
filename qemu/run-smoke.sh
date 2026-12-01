#!/bin/bash
# Boot the GKI Image under QEMU virt and run the smoke-test initramfs.
set -e
D="$(cd "$(dirname "$0")" && pwd)"
K="${1:-$HOME/app/gki-6.12/kernel/out-gki-arm64/arch/arm64/boot/Image}"
[ -s "$K" ] || { echo "no Image at $K"; exit 1; }
exec qemu-system-aarch64 \
	-M virt -cpu cortex-a72 -smp 4 -m 2048 \
	-kernel "$K" \
	-initrd "$D/initramfs.cpio.gz" \
	-append "console=ttyAMA0 rdinit=/init panic=-1" \
	-nographic -no-reboot
