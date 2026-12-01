# unified9830 on GKI 6.12

Unified kernel for the Samsung Exynos 990 family, built on the real Google
GKI base (kernel/common `android16-6.12`, Linux 6.12.97), not on a Samsung
tree.

## Devices covered by the single Image

| Device | Codenames | DTB |
|---|---|---|
| Galaxy S20 | x1s, x1slte | `exynos990-x1s.dtb`, `exynos990-x1slte.dtb` |
| Galaxy S20 Ultra | z3s | `exynos990-z3s.dtb` |
| Galaxy Note20 | c1s | `exynos990-c1s.dtb` |
| Galaxy S20 FE | r8s | `exynos990-r8s.dtb` |
| Galaxy S20+ / Note20 Ultra | y2s, c2s | reuse the x1s/c1s board code, DTS not upstream yet |

One `Image` for every device; the per-device DTB selects panel, touch,
fingerprint and the rest at runtime, same model as the 4.19 backport tree.

## Layout

- `kernel/` — Google GKI clone (branch `android16-6.12`, base `5a9b268fa`)
- `kernel/arch/arm64/configs/unified9830.config` — unified fragment
- `gki-build.sh` — `gki_defconfig` + fragment, `LLVM=1`, `Image` + `dtbs`
- `qemu/` — freestanding aarch64 init + QEMU virt smoke harness

## Toolchain

- clang 23.1.5 + ld.lld 23 (system) — the 4.19 project's clang 12 cannot
  build 6.12.
- `LLVM=1`, `ARCH=arm64`.

## Exynos 990 support

The GKI tree has no Exynos 990 platform code, so it is backported from
upstream mainline:

- `drivers/clk/samsung/clk-exynos990.c` — CMU_TOP, HSI0, PERIS (v6.15)
- `include/dt-bindings/clock/samsung,exynos990.h` (v6.15)
- `drivers/clk/samsung/clk-pll.{c,h}` — pll_0717x/0718x/0732x (upstream
  commit `4a450ed26c58`)
- `drivers/pinctrl/samsung/pinctrl-exynos-arm64.c` — Exynos 990 banks
- `drivers/pinctrl/samsung/pinctrl-samsung.{c,h}` — compatible
- `drivers/soc/samsung/exynos-chipid.c` — `EXYNOS990`
- `arch/arm64/boot/dts/exynos/exynos990.dtsi` — SoC dtsi
- `arch/arm64/boot/dts/exynos/exynos990-pinctrl.dtsi`
- `arch/arm64/boot/dts/exynos/exynos990-*.dts` — board files
- `arch/arm64/boot/dts/exynos/exynos990-z3s.dts` — minimal bring-up board

Board support is selected by DTB compatible string; there is no per-device
kernel flavour.

## Status

- [x] GKI 6.12.97 base cloned and building as a clean arm64 Image
- [x] QEMU virt smoke test of the base Image (`/proc/version` etc.)
- [x] Exynos 990 clocks, PLLs, pinctrl, chipid and SoC dtsi backported
- [x] Per-device DTBs: x1s, x1slte, z3s, c1s, r8s
- [ ] Boot test on z3s via uniLoader
- [ ] ACPM/S2MPS19, UFS, USB gadget, touch, PCIe/WiFi, Panfrost

## Boot chain (z3s)

Stock S-LK cannot boot a mainline kernel directly. The proven chain is

    S-Boot -> S-LK -> uniLoader -> Image + DTB + initramfs

uniLoader embeds the kernel, DTB and ramdisk and programs the DECON trigger
so the bootloader-lit framebuffer keeps refreshing under Linux. The payload
is packed into the Android boot-v2 container expected by S-LK and written to
the `lk3rd` + `boot` partitions; S-Boot, PIT, modem and efs are never
touched. uniLoader itself is `ivoszbg/uniLoader` with the `x1s` board
(1440x3200 panel, same DECON base as z3s).

## Notes

- GKI carries no Exynos 990 drivers. The port adds them on top of the GKI
  base; nothing is taken from a Samsung kernel tree.
- Vendor modules from the 4.19 kernel cannot be used with 6.12 (no ABI
  compatibility), so the drivers that matter must live in-tree.
- The GKI config has no VT/devtmpfs (Android userspace does not need them);
  the unified fragment turns them on for a normal Linux userspace.
- The GKI `gki_defconfig` has `CONFIG_VT`/`CONFIG_DEVTMPFS` off; the
  fragment enables them plus `simpledrm`/fbcon for the display console.
