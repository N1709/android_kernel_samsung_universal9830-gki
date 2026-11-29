# unified9830 on GKI 6.12

Unified kernel for the Samsung Exynos 990 family, built on the real Google
GKI base (kernel/common `android16-6.12`, Linux 6.12.97), not on a Samsung
tree.

## Devices covered by the single Image

| Device | Codenames |
|---|---|
| Galaxy S20 | x1s, x1slte |
| Galaxy S20+ | y2s, y2slte |
| Galaxy S20 Ultra | z3s |
| Galaxy Note20 | c1s, c1slte |
| Galaxy Note20 Ultra | c2s, c2slte |
| Galaxy S20 FE | r8s |

One `Image` for every device; the per-device DTB selects panel, touch,
fingerprint and the rest at runtime, same model as the 4.19 backport tree.

## Layout

- `kernel/` — Google GKI clone (branch `android16-6.12`)
- `kernel/arch/arm64/configs/unified9830.config` — unified fragment
- `~/gki-build.sh` — `gki_defconfig` + fragment, `LLVM=1`, output `out-gki-arm64`

## Toolchain

- clang 23.1.5 + ld.lld 23 (system) — the 4.19 project's clang 12 cannot
  build 6.12.
- `LLVM=1`, `ARCH=arm64`.

## Status

- [x] GKI 6.12.97 base cloned and building as a clean arm64 Image
- [ ] Exynos 990 platform support (clocks, pinctrl, PMIC, UFS, USB, display)
- [ ] Per-device DTBs (x1s/y2s/z3s/c1s/c2s/r8s)
- [ ] Boot test on z3s (Samsung has no fastboot boot: use recovery fastbootd
      `adb reboot fastboot` + `fastboot flash boot boot.img`, or `adb sideload`
      of an AnyKernel zip)

## Notes

- GKI carries no Exynos 990 drivers. The port adds them on top of the GKI
  base; nothing is taken from a Samsung kernel tree.
- Vendor modules from the 4.19 kernel cannot be used with 6.12 (no ABI
  compatibility), so the drivers that matter must live in-tree.
