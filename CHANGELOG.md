# Changelog

## v3 (2026-12-22)

- Added support for [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS),
  which runs full Linux distributions (Debian, Ubuntu and others) in
  containers: SysV IPC, PID namespaces, devtmpfs, the `addrtype` netfilter
  match, IPv6 NAT, and tmpfs ACLs and xattrs are now on. The Droidspaces app
  isn't included
- Containers are privileged by default: root inside one is root on the
  tablet. Only run distributions and software you trust
- Unprivileged containers aren't supported (user namespaces stay off to limit
  attack surface), and neither are container CPU and process limits (they
  would break the GKI module interface)
- Lazy RCU is on by default: cleanup work that isn't urgent is batched, so idle
  CPUs are woken less often. Battery savings haven't been measured yet. Boot
  with `rcutree.enable_rcu_lazy=0` to turn it off
- Fewer repeated wake attempts while leaving suspend (s2idle), from Sultan
  Alsawaf
- Faster `memcmp`, from Arm's optimized-routines: 16-23% faster for 64 to 256
  bytes in a test on the Pad 7, but 10% slower for 4 KB on the prime core. The
  SIMD part is left out because it isn't safe inside the kernel
- Fixed a reference leak and a missing unlock in WALT's input boost, from
  Thomas (GustavoMends' sm8635 tree). WALT is a module that comes with the ROM,
  so flashing this zip alone doesn't add this fix
- Linux 6.1.194, KernelSU-Next and SUSFS are unchanged from v2, so the
  manager is the same
- Keeps the android14-6.1 GKI module interface for stock HyperOS
  OS3.0.304.0 and other GKI ROMs

## v2 (2026-12-13)

- Linux 6.1.194 from Android's `android14-6.1-lts` branch (v1 was 6.1.182)
- KernelSU-Next and SUSFS are unchanged from v1, so the manager is the same
- RNDIS is now a module, as in stock HyperOS: RNDIS USB tethering uses the
  ROM's `usb_f_rndis` module
- Keeps the android14-6.1 GKI module interface for stock HyperOS
  OS3.0.304.0 and other GKI ROMs

## v1 (2026-11-24)

First standalone release of SilverArrow for the Xiaomi Pad 7 (uke).

Kernel `6.1.182-SilverArrow-android14-11-14485-gd153dc47cbdb`

- Linux 6.1.182 from Android's `android14-6.1-lts` branch (stock HyperOS ships 6.1.138)
- Qualcomm `KERNEL.PLATFORM.3.0.r1-13600` merged
- KernelSU-Next v3.4.2 (version 33555) built in. No `init_boot` patching or LKM needed
- SUSFS v2.4.0 built in, with all its features on. KernelSU-Next's separate
  SUSFS module isn't needed and won't load
- Built with clang 21, ThinLTO and `-O3`
- BBR TCP congestion control as the default
- New `pm_async=off` boot parameter to turn off asynchronous suspend/resume
- Xiaomi's MIHW powersave, perf_helper, NTAG (FM19511) and charger_partition drivers from the uke kernel source
- Production builds: PMIC GLINK client, PM advanced and CIFS debug turned off
- Keeps the android14-6.1 GKI module interface, so it loads the modules stock
  HyperOS OS3.0.304.0 and other GKI ROMs ship (all 3612 kernel symbols checked)
- AnyKernel3 installer that replaces only the kernel in the active slot's `boot`
  (with arm64 busybox and magiskboot from Magisk v31.1: uke can't run
  AnyKernel3's 32-bit tools)
- KernelSU-Next manager v3.4.2-200-g32e25d58 (33555) attached to the release:
  KernelSU-Next's CI build of the imported commit, signed with their release
  key. The v3.4.2 release manager doesn't support this kernel (UAPI 6)
- Spoofed build of the same manager (random package name) attached as well
