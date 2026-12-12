# SilverArrow for Xiaomi Pad 7 (uke)

SilverArrow is a performance and battery kernel for the Xiaomi Pad 7 (uke)
with KernelSU-Next and SUSFS built in. It's released as an AnyKernel3 zip
that can be flashed from recovery or from the KernelSU / KernelSU-Next manager. Each
release also carries the KernelSU-Next manager APK that matches it.

The zip replaces only the kernel in the active slot's `boot` partition.
On uke, `boot` holds just the kernel (boot header v4): the ramdisk is in
`init_boot` and the DTBs and first-stage modules are in `vendor_boot`.

uke's CPU cores are 64-bit only, so AnyKernel3's 32-bit tools can't run on
it. `tools/` carries the arm64 `busybox`, `magiskboot` and `magiskpolicy` from
the official Magisk v31.1 APK instead. AnyKernel3's other tools (`fec`,
`httools_static`, `lptools_static`, `snapshotupdater_static`) are 32-bit
only and are left out: they're only needed for flashing dtbo or dlkm images,
which this zip doesn't.

See [INSTALL.md](INSTALL.md) for how to flash it and how to go back, and
[CHANGELOG.md](CHANGELOG.md) for what's in each release.

## Which ROMs it works on

SilverArrow keeps the android14-6.1 GKI module interface (KMI generation 11),
so it loads the modules any GKI ROM already ships. The installer checks that
the device is `uke` and that the kernel being replaced is a `6.1.x-android14`
GKI kernel, and stops otherwise.

Every build is checked against the kernel symbols that stock HyperOS
OS3.0.304.0.WOZMIXM's 788 modules import (`kmi/`). If a symbol's CRC changes
or goes missing, or if a stock module's driver is also built into the kernel,
`build.sh` stops before packaging.

An unlocked bootloader is required. If a KernelSU LKM-patched `init_boot` is
installed, restore the stock `init_boot` first: KernelSU-Next is already in
this kernel.

## Building

The kernel source and config come from the AxionOS tree this repo lives in
(`kernel/xiaomi/sm8635` on the `SilverArrow` branch,
`device/xiaomi/uke/configs/kernel`, and `prebuilts/clang` r563880c).

```bash
./build.sh            # kernel + KMI check + out/dist/SilverArrow-KSUN-SUSFS-uke-<date>.zip
./build.sh --clean    # same, from an empty object dir
./release.sh v1       # GitHub release v1: newest zip, KernelSU-Next manager, CHANGELOG.md notes
```

`build.sh` builds from a git worktree at `out/src`, so the ROM tree can stay
on `sixteen`.

To add another ROM's modules to the KMI check:

```bash
kmi/kmi_check.py dump kmi/<rom>.txt <extracted vendor_boot> <vendor_dlkm> <system_dlkm>
```

## Credits

AnyKernel3 by osm0sis (see `AnyKernel3.md`), KernelSU-Next, SUSFS by
simonpunk ([susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu)) and pershoot's
KernelSU-Next SUSFS integration.
