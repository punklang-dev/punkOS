# punkOS 0.2

A real, bootable **UEFI x86-64 graphical Operating System** written in **100% pure [punk](https://github.com/punklang-dev/punk)** — compiled directly to a **61 KB `BOOTX64.EFI`** PE32+ executable with zero C, zero Rust, zero LLVM, zero assembly files, and zero `libc`.

## Highlights
- **Zero-flicker RAM double-buffering**: allocates a full RAM backbuffer via UEFI `AllocatePages` and flips atomically to GOP TrueColor VRAM (`1280x800`) via `rep movsq`.
- **6 built-in hardware drivers**: `GPU` (UEFI GOP), `KBD` (UEFI/USB), `MOU` (bare-metal PS/2 i8042 + UEFI Absolute/Simple Pointer), `USB` (xHCI), `DSK` (FAT32), `NET` (`EFI_SIMPLE_NETWORK_PROTOCOL`).
- **Desktop environment**: 3 switchable themes, draggable windows, dock, live uptime clock, interactive shell (`punkTerm`), and built-in `punkWeb 0.2` portal.

## Run in QEMU + OVMF

```bash
./run_qemu.sh
```

## Boot on a real PC via USB

1. Copy `EFI/BOOT/BOOTX64.EFI` onto any FAT32 USB drive at `/EFI/BOOT/BOOTX64.EFI`.
2. Disable Secure Boot in BIOS/UEFI, open the Boot Menu (`F12`/`F8`/`F11`), and select `UEFI: <your USB>`.

## Build from source

Requires the **[`punklang-dev/punk`](https://github.com/punklang-dev/punk)** compiler:

```bash
punk --target=uefi punkos.pnk EFI/BOOT/BOOTX64.EFI
```

## License

Dual-licensed under `MIT OR Apache-2.0`.
