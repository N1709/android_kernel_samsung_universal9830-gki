#!/bin/bash
# Build the tiny initramfs used for QEMU smoke tests.
set -e
D="$(cd "$(dirname "$0")" && pwd)"
R="$D/root"
rm -rf "$R"
mkdir -p "$R"
clang --target=aarch64-linux-gnu -nostdlib -static -O2 -fno-stack-protector \
      -o "$R/init" "$D/init.c"
( cd "$R" && find . -print0 | cpio --null -o -H newc 2>/dev/null | gzip -9 ) \
      > "$D/initramfs.cpio.gz"
ls -l "$D/initramfs.cpio.gz"
