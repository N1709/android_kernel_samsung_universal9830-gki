#!/usr/bin/env python3
"""Pack uniLoader + the stock S-LK device tree into an Android boot image v2
that Samsung S-LK accepts on the Exynos 990 (z3s).

Layout copies the stock boot.img header of the z3s:

    kernel_addr  0x10008000   (uniLoader TEXT_BASE 0x87000000 by default)
    ramdisk_addr 0x11000000   (ramdisk_size 0, payload is embedded)
    tags_addr    0x10000100
    dtb_addr     0x11f00000   (0x10000000 + 0x1f00000)
    page_size    2048, header_version 2

uniLoader carries Image + DTB + initramfs inside itself (blob/), so the
outer ramdisk is empty; the S-LK dtb is only there because S-LK expects a
dtb section in the container.

usage: pack-uniloader-z3s.py UNILOADER S_LK_DTB OUTPUT
"""

import hashlib
import os
import struct
import sys

PAGE = 2048
HEADER_V2_SIZE = 1660

DEFAULT_KERNEL_ADDR = 0x87000000   # uniLoader CONFIG_TEXT_BASE
DEFAULT_RAMDISK_ADDR = 0x11000000  # stock
DEFAULT_TAGS_ADDR = 0x10000100     # stock
DEFAULT_DTB_ADDR = 0x11F00000      # stock (0x10000000 + 0x1f00000)
DEFAULT_CMDLINE = b"earlycon=samsung,0x10540000,115200 ignore_loglevel"
OS_VERSION = 0x220001AB            # stock (Android 13 / API 34-ish)


def align(n):
    return (n + PAGE - 1) & ~(PAGE - 1)


def sha1_id(data):
    h = hashlib.sha1(data)
    h.update(struct.pack("<I", len(data)))
    return h.digest()


def check_fdt(path, data):
    if len(data) < 40 or data[:4] != b"\xd0\x0d\xfe\xed":
        sys.exit(f"{path}: not a flattened device tree (bad magic)")
    totalsize = struct.unpack(">I", data[4:8])[0]
    if totalsize != len(data):
        print(f"note: {path}: FDT totalsize {totalsize} != file size {len(data)}")
    return totalsize


def main(argv):
    if len(argv) != 4:
        sys.exit(__doc__.strip().splitlines()[-1])

    uniloader_path, dtb_path, out_path = argv[1:]

    kernel = open(uniloader_path, "rb").read()
    dtb = open(dtb_path, "rb").read()

    if not kernel:
        sys.exit("uniLoader binary is empty")
    check_fdt(dtb_path, dtb)

    cmdline = DEFAULT_CMDLINE
    if len(cmdline) > 511:
        sys.exit("cmdline too long")

    ids = b"".join(sha1_id(x) for x in (kernel, b"", b"", b"", dtb))
    ids = ids.ljust(32, b"\x00")

    header = struct.pack("<8s10I16s512s32s1024s", b"ANDROID!", len(kernel),
                         DEFAULT_KERNEL_ADDR, 0, DEFAULT_RAMDISK_ADDR, 0, 0,
                         DEFAULT_TAGS_ADDR, PAGE, 2, OS_VERSION,
                         b"", cmdline, ids, b"")
    header += struct.pack("<IQI", 0, 0, HEADER_V2_SIZE)  # recovery_dtbo + header_size
    header += struct.pack("<IQ", len(dtb), DEFAULT_DTB_ADDR)
    assert len(header) == HEADER_V2_SIZE, len(header)

    out = bytearray(header)
    out += b"\x00" * (align(len(out)) - len(out))
    out += kernel
    out += b"\x00" * (align(len(kernel)) - len(kernel))
    # ramdisk, second and recovery_dtbo are all empty
    out += dtb
    out += b"\x00" * (align(len(dtb)) - len(dtb))

    with open(out_path, "wb") as f:
        f.write(out)

    # Read the file back and verify every field/section offset.
    with open(out_path, "rb") as f:
        img = f.read()
    ks, ka, rs, ra, ss, sa, ta, ps, hv, osv = struct.unpack("<10I", img[8:48])
    hs = struct.unpack("<I", img[1644:1648])[0]
    dsz, da = struct.unpack("<IQ", img[1648:1660])
    assert (ks, ka, rs, ra, ss, sa, ta, ps, hv, hs) == (
        len(kernel), DEFAULT_KERNEL_ADDR, 0, DEFAULT_RAMDISK_ADDR, 0, 0,
        DEFAULT_TAGS_ADDR, PAGE, 2, HEADER_V2_SIZE)
    assert (dsz, da) == (len(dtb), DEFAULT_DTB_ADDR)
    assert img[align(HEADER_V2_SIZE):align(HEADER_V2_SIZE) + len(kernel)] == kernel
    dtb_off = align(HEADER_V2_SIZE) + align(len(kernel))
    assert img[dtb_off:dtb_off + len(dtb)] == dtb
    assert len(img) == dtb_off + align(len(dtb))

    print(f"output    {out_path} ({len(img)} bytes)")
    print(f"kernel    {uniloader_path} -> {len(kernel)} bytes @ {ka:#x}")
    print(f"dtb       {dtb_path} -> {len(dtb)} bytes @ {da:#x} (file offset {dtb_off})")
    print(f"page      {ps}, header v{hv} ({hs}), cmdline {cmdline.decode()}")


if __name__ == "__main__":
    main(sys.argv)
