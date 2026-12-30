# punkOS 0.5 — True Bare-Metal Multi-Window UEFI Operating System

**100% written in [`punk 0.7.0`](https://github.com/punklang-dev/punk) — ZERO Linux kernel, ZERO C, ZERO `libc`, ZERO GRUB, ZERO external libraries.**

A single **156 KB static x86-64 PE32+ UEFI executable** (`EFI/BOOT/BOOTX64.EFI`) that boots directly on real UEFI x86-64 hardware or QEMU + OVMF into a modern anti-aliased glassmorphic multi-window desktop environment.

![punkOS 0.5 Multi-Window Desktop](assets/punkos05_desktop.png)

## What's New in punkOS 0.5

- **Real Multi-Window Compositing Window Manager (`os_wm.pnk`)**: Up to 8 simultaneous overlapping, focusable (`z-order`), draggable, **resizable** (bottom-right grip) windows with Close, Minimize-to-Dock, and Maximize/Restore traffic lights.
- **Hardware-Enforced Clipping & Cached Aurora Wallpaper (`uefi_rt.pnk`)**: Every window body and card is clipped in x86-64 assembly (`uefi_set_clip` / `uefi_clear_clip`), and dragging/resizing restores the cached wallpaper in ~0.4 ms via `rep movsq`.
- **2026 Anti-Aliased Glassmorphic Desktop (`os_gfx.pnk`, `os_font.pnk`)**: 4 embedded anti-aliased Noto Sans + DejaVu Sans Mono fonts (`PUNKFONT.DAT`, 24 KB), floating Glass App Launcher (top-left), Control Center (top-right), 8-app dock with running/minimized dots, 4 themes, and 0.02 ms direct-VRAM cursor with **1:1 zero-grab QEMU VMMouse** (+ UEFI Pointer + PS/2 8042 fallbacks for real hardware).
- **Embedded Bare-Metal `punk` Script Interpreter (`os_interp.pnk`)**: Edit `.pnk` files on FAT32 in `punkIDE` and click **`Run >`** (or run `run DEMO.PNK` in `punkTerm`) to execute `punk` code directly inside the OS with live console output.
- **Interactive Browser + Real TCP/IP + HTML Renderer (`os_net.pnk`, `os_apps.pnk`)**: Editable URL bar + real `EFI_SNP` Ethernet II, ARP, IPv4, ICMP Ping, UDP/DNS, TCP, HTTP/1.0, and word-wrapped HTML rendering (`<h1>`, `<h2>`, `<p>`, `<a>`, `<head>`/`<script>`/`<style>` stripping).
- **Full FAT32 CRUD + Unix-Style Shell (`punkTerm`)**: `ls`, `cat <file>`, `touch <file>`, `rm <file>`, `edit <file>`, `run <file>`, `ps`, `kill <pid>`, `ifconfig`, `ping`, `http`/`fetch`, `uname`, `theme`, `clear`, `reboot`, `off`.
- **8 Native Resizable Apps**: `punkWeb OS Browser`, `punkTerm Shell`, `Files (FAT32)` (`+ New .pnk` & `Del`), `punkIDE` + Live Runner, `System Monitor & Task Manager` (live `Focus` / `Kill`), `Calculator`, `Settings`, and playable **`punk3D Arena`** raycaster with shaded pillars and minimap.

| `punkIDE` + Live Interpreter | `punk3D Arena` + Multi-Window Overlap |
|---|---|
| ![punkIDE Live Run](assets/punkos05_ide_run.png) | ![punk3D + Calc](assets/punkos05_3d_calc.png) |

## Quick Start (QEMU + OVMF)

```bash
./run_qemu.sh
```

Or build a bootable 34 MiB FAT32 USB image (zero root, zero `mtools` required):

```bash
python3 build_img.py punkOS.img EFI/BOOT/BOOTX64.EFI
```

Flash to a USB stick (UEFI x86-64 PC):

```bash
sudo ./flash_usb.sh /dev/sdX
```

## Architecture & Honest Roadmap

`punkOS 0.5` boots via UEFI Boot Services (`GOP` framebuffer, `EFI_SNP` Ethernet, `SimpleFileSystem` FAT32, `SimpleTextInputEx`, `VMMouse` / `AbsolutePointer` / `PS/2 8042`) with all graphics, window management, networking, HTML rendering, and script execution compiled 100% natively from `punk` source.

**Next Bare-Metal Kernel Milestones (v0.6 -> v1.0)**:
- `ExitBootServices()` + native x86-64 PML4 virtual memory & 4-level paging
- APIC/PIT timer interrupts & preemptive Ring-3 user-space ELF64 process loader
- Native PCIe drivers (AHCI/NVMe, xHCI USB, Intel/Realtek NICs) & bare-metal TLS 1.3
