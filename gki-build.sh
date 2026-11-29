#!/bin/bash
# Build the unified Exynos 990 kernel on the Google GKI 6.12 base.
# usage: gki-build.sh [outdir] [localversion]
set -e
K="$HOME/app/gki-6.12/kernel"
OUT="${1:-out-gki-arm64}"
LV="${2:--gki612-universal9830+}"
cd "$K"
mkdir -p "$OUT"
make O="$OUT" ARCH=arm64 LLVM=1 gki_defconfig
scripts/kconfig/merge_config.sh -m -O "$OUT" "$OUT/.config" arch/arm64/configs/unified9830.config
scripts/config --file "$OUT/.config" --set-str LOCALVERSION "$LV"
make O="$OUT" ARCH=arm64 LLVM=1 olddefconfig
grep -E '^CONFIG_LOCALVERSION=|^CONFIG_CC_VERSION_TEXT=' "$OUT/.config" || true
make O="$OUT" ARCH=arm64 LLVM=1 KCFLAGS=-Wno-error -j"$(nproc)" Image
rc=$?
echo "BUILD_RC=$rc"
exit $rc
