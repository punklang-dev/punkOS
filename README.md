<div align="center">

# punkOS

**A 62 KB Bootable UEFI x86-64 Graphical Operating System written 100% in [`punk 0.6.0`](https://github.com/punklang-dev/punk).**  
**Zero C · Zero Assembly Files · Zero GRUB · Zero EDK2 · Zero `gnu-efi` · Zero Flicker.**

[![Architecture](https://img.shields.io/badge/arch-x86--64%20UEFI%20PE32%2B-111111?style=flat-square)](#architecture)
[![Size](https://img.shields.io/badge/BOOTX64.EFI-62%20KB-00c853?style=flat-square)](#architecture)
[![Drivers](https://img.shields.io/badge/native%20drivers-6%20active-2979ff?style=flat-square)](#native-hardware-drivers)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-555555?style=flat-square)](#license)

</div>

---

## Overview

**punkOS** boots directly on real x86-64 UEFI hardware (from a standard FAT32 USB stick) or in QEMU/OVMF, launching a smooth, zero-flicker graphical desktop environment compiled straight from [`punkos.pnk`](punkos.pnk) with **`punk 0.6.0`** into a standalone **62 KB** `EFI/BOOT/BOOTX64.EFI` binary.

---

## Architecture

```text
  UEFI Firmware (Real PC or QEMU OVMF)
                 │
                 ▼
      EFI/BOOT/BOOTX64.EFI (62 KB PE32+, 100% punk 0.6.0)
                 │
    ┌────────────┼────────────┬─────────────────┐
    ▼            ▼            ▼                 ▼
  GOP GPU    RAM Backbuf   PS/2 i8042 +     PCI / Disk /
  Driver    (rep movsq)   UEFI Pointer      Net / USB
                 │
                 ▼
     Graphical Desktop UI (Zero Flicker)
```

- **Zero-Flicker Double Buffering**: Allocates an offscreen RAM backbuffer via UEFI `AllocatePages`, renders the full desktop, windows, taskbar, and cursor in RAM, and flushes atomically to VRAM via `uefi_present()` (`rep movsq`).
- **Dual Mouse Input Stack**: Supports both UEFI `AbsolutePointer`/`SimplePointer` protocols AND a bare-metal **PS/2 i8042 hardware driver** using direct x86 I/O ports (`port_in8` / `port_out8`).

---

## Native Hardware Drivers

| Driver | Status | Implementation |
|---|---|---|
| `GPU` | Active | UEFI Graphics Output Protocol (GOP) + RAM double buffer |
| `KBD` | Active | UEFI `SimpleTextInput` + PS/2 scancode support |
| `MOU` | Active | Bare-metal PS/2 i8042 (`0x60`/`0x64`) + UEFI Pointer protocols |
| `USB` | Active | UEFI USB/HID bus detection |
| `DSK` | Active | UEFI Block I/O storage probing |
| `NET` | Active | UEFI SNP/network interface probing |

---

## Quick Start (QEMU / OVMF)

```bash
git clone https://github.com/punklang-dev/punkOS.git
cd punkOS
./run_qemu.sh
```

> **Requirements for QEMU testing:** `qemu-system-x86_64` and `ovmf` (`sudo apt install qemu-system-x86 ovmf`).

---

## Booting on a Real PC from a USB Stick

1. Format a USB drive as **FAT32** (GPT or MBR).
2. Copy the `EFI/` folder from this repository to the root of the USB drive so the path is:
   ```text
   /EFI/BOOT/BOOTX64.EFI
   ```
3. Reboot your PC, enter your UEFI Boot Menu (`F12`, `F8`, `F2`, or `ESC`), disable Secure Boot if enabled, and select your USB drive.

---

## Rebuilding from Source

```bash
git clone https://github.com/punklang-dev/punk.git
./punk/punk --target=uefi punkos.pnk EFI/BOOT/BOOTX64.EFI
```

---

## Ecosystem

- [**`punk`**](https://github.com/punklang-dev/punk) — Core language, self-hosted compiler & 9-chapter documentation
- [**`punk-examples`**](https://github.com/punklang-dev/punk-examples) — 3D DOOM, Breakout, algorithms & systems demos
- [**`punkWeb`**](https://github.com/punklang-dev/punkWeb) — 100% native zero-dependency Linux desktop web browser

## License

Dual-licensed under **MIT OR Apache-2.0**.
