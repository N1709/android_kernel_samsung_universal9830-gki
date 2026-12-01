#!/bin/bash
# Assemble the z3s stage A boot image:
#   GKI Image + exynos990-z3s.dtb + bring-up initramfs -> uniLoader -> boot.img
set -euo pipefail

GKI=${GKI:-$HOME/app/gki-6.12}
UL=${UL:-$HOME/app/uniLoader}
OUT=${OUT:-$HOME/app/gki-6.12/out-z3s}
SLK_DTB=${SLK_DTB:-/tmp/slk-stock.dtb}

IMAGE=$GKI/kernel/out-gki-arm64/arch/arm64/boot/Image
DTB=$GKI/kernel/out-gki-arm64/arch/arm64/boot/dts/exynos/exynos990-z3s.dtb
RAMDISK=$GKI/stageA/ramdisk.cpio.gz

for f in "$IMAGE" "$DTB" "$RAMDISK" "$SLK_DTB"; do
	[ -s "$f" ] || { echo "missing: $f" >&2; exit 1; }
done
mkdir -p "$OUT"

echo "[1/4] staging payload"
install -m644 "$IMAGE" "$UL/blob/Image"
install -m644 "$DTB" "$UL/blob/dtb"
install -m644 "$RAMDISK" "$UL/blob/ramdisk"

echo "[2/4] rebuilding uniLoader (x1s config, embedded payload)"
make -C "$UL" ARCH=aarch64 CROSS_COMPILE=aarch64-linux-gnu- -j6 >/dev/null
install -m755 "$UL/uniLoader" "$OUT/uniLoader-z3s"
cp "$UL/uniLoader" "$OUT/uniLoader-z3s.img" 2>/dev/null || true
ls -la "$OUT/uniLoader-z3s"

echo "[3/4] packing boot.img v2"
python3 "$GKI/tools/pack-uniloader-z3s.py" "$OUT/uniLoader-z3s" "$SLK_DTB" "$OUT/boot-z3s-stageA.img"

echo "[4/4] checksums"
sha256sum "$IMAGE" "$DTB" "$RAMDISK" "$OUT/uniLoader-z3s" "$OUT/boot-z3s-stageA.img"
