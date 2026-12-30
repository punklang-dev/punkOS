# punkOS 0.4 — Bare-Metal UEFI Graphical Operating System

**100% written in [`punk 0.7.0`](https://github.com/punklang-dev/punk)** — **0 C, 0 Linux kernel, 0 `libc`, 0 GRUB, 0 external runtime.**  
Compiles directly from 5 `.pnk` modules into a single **~119 KB static x86-64 PE32+ UEFI binary** (`BOOTX64.EFI`) that boots in QEMU+OVMF or from a real USB stick on x86-64 UEFI PCs.

<p align="center">
  <img src="assets/punkos03_desktop.png" alt="punkOS 0.4 Desktop — Obsidian Midnight" width="760">
</p>

<details>
<summary>More Live QEMU + OVMF Screenshots (Terminal TCP/IP + HTTP, Hardware Monitor, Daylight Theme)</summary>
<p align="center">
  <img src="assets/punkos03_terminal.png" alt="punkTerm Shell executing real ICMP ping and HTTP/1.0 fetch" width="760"><br>
  <em>punkTerm executing real bare-metal Ethernet + ARP + IPv4 + ICMP Ping + TCP + HTTP/1.0 fetch over EFI_SNP.</em>
</p>
<p align="center">
  <img src="assets/punkos03_monitor.png" alt="System Monitor Hardware Telemetry" width="760"><br>
  <em>Real-time Hardware Telemetry: GOP resolution, 128 KB kernel RAM + backbuffer, live NIC MAC/TX/RX counters, and active UEFI driver pills.</em>
</p>
<p align="center">
  <img src="assets/punkos03_daylight.png" alt="punkOS 0.4 Daylight Theme" width="760"><br>
  <em>Daylight theme (4 built-in themes: Obsidian Midnight, Nord Frost, Cyberpunk, Daylight).</em>
</p>
</details>

---

## What's Real in punkOS 0.4

| Subsystem | Implementation | Details |
|---|---|---|
| **Boot & Kernel** | Static x86-64 PE32+ (`BOOTX64.EFI`, ~119 KB) | Native `punk --target=uefi` codegen, zero bootloader/GRUB |
| **Display Compositor** | UEFI GOP 32-bit TrueColor + RAM backbuffer | Auto native resolution (`1280×800`, `1920×1080`, …), zero-flicker blit, rounded windows + drop shadows, draggable titlebars |
| **Typography** | `os_font.pnk` (Anti-Aliased Noto Sans + DejaVu Sans Mono (PUNKFONT.DAT, 24 KB)) | 100% native bitmap font, crisp scaling (`1×`, `2×`, `3×`), zero FreeType |
| **Storage (FAT32)** | Real `EFI_SIMPLE_FILE_SYSTEM` | Directory listing (`ls` / Files Explorer), file read (`cat` / `punkEdit`), and **real persistent write to FAT32** (`Save to Disk`) |
| **Networking (TCP/IP)** | Real `EFI_SIMPLE_NETWORK` (`os_net.pnk`) | Raw Ethernet II frames, ARP resolution, IPv4 checksums, ICMP Echo (`ping`), UDP + DNS A-record resolver, TCP 3-way handshake, and live `HTTP/1.0 GET` (`fetch`) |
| **Hardware Clock** | Real `EFI_RUNTIME_SERVICES->GetTime` | Live `HH:MM:SS` hardware RTC clock in the top bar |
| **Input & Power** | UEFI Keyboard + Absolute/Simple Pointer + ACPI | Mouse drag & click, F1–F7 app switcher, `t` theme cycler, real UEFI `Reboot` & `Shutdown` |

### 7 Built-in Native Desktop Apps
1. **punkWeb OS Browser** (`F1`) — Start Portal, Live Network tab with one-click HTTP/1.0 `Fetch!`, `punk 0.7` syntax guide, real benchmark chart, and hardware driver diagnostics.
2. **punkTerm Shell** (`F2`) — Interactive root shell with `help`, `ls`, `cat`, `ifconfig`, `ping`, `fetch` / `http`, `uname` / `sysinfo`, `theme`, `clear`, `reboot`, `off`.
3. **Files Explorer** (`F3`) — Live UEFI FAT32 volume viewer (`/`); click any file to open it directly in `punkEdit`.
4. **punkEdit Studio** (`F4`) — Line-numbered text & code editor with keyboard typing, Enter/Backspace, Load Welcome, and persistent **Save to Disk** (writes directly to FAT32).
5. **System Monitor** (`F5`) — Live GOP resolution, kernel RAM, real Ethernet MAC + TX/RX frame counters, live activity waveform, and hardware driver status pills.
6. **Calculator** (`F6`) — 64-bit desktop calculator with full mouse keypad.
7. **Settings & About** (`F7`) — Live 4-theme switcher (**Obsidian Midnight**, **Nord Frost**, **Cyberpunk**, **Daylight**) + hardware Reboot / Power Off.

---

## Architecture (5 Modular `.pnk` Files)

| File | Responsibility |
|---|---|
| [`punkos.pnk`](punkos.pnk) | Main kernel entry, 128 KB flat kernel memory map, event loop, window drag/focus, `punkTerm` command dispatcher |
| [`os_font.pnk`](os_font.pnk) | 5×7 full ASCII mixed-case bitmap font renderer + packed string/integer/MAC helpers |
| [`os_net.pnk`](os_net.pnk) | Bare-metal Ethernet II + ARP + IPv4 + ICMP Ping + UDP/DNS + TCP + HTTP/1.0 stack over `EFI_SNP` |
| [`os_gfx.pnk`](os_gfx.pnk) | 4-theme palette engine, rounded-rect & shadow compositor, top bar (RTC clock + driver pills), floating dock, Mohawk logo |
| [`os_apps.pnk`](os_apps.pnk) | All 7 native graphical desktop applications |
| [`build_img.py`](build_img.py) | Zero-dependency pure-Python builder for a spec-compliant bootable MBR + FAT32 EFI System Partition `.img` |
| [`flash_usb.sh`](flash_usb.sh) | Safe interactive USB flasher for real x86-64 UEFI PCs |

---

## Quick Start

### 1. Run in QEMU + OVMF (Recommended)
```bash
sudo apt install qemu-system-x86 ovmf
git clone https://github.com/punklang-dev/punkOS.git
cd punkOS
./run_qemu.sh
```
To test building and booting the standalone FAT32 disk image:
```bash
./run_qemu.sh --img
```

### 2. Compile from Source with `punk 0.7.0`
```bash
mkdir -p EFI/BOOT
punk --target=uefi punkos.pnk EFI/BOOT/BOOTX64.EFI
python3 build_img.py punkOS.img EFI/BOOT/BOOTX64.EFI
```

### 3. Boot on Real Hardware (USB Drive)
```bash
sudo ./flash_usb.sh /dev/sdX
```
Reboot your PC, enter the UEFI Boot Menu (`F12`/`F11`/`F8`/`ESC`), disable Secure Boot if enabled, and select your USB drive in UEFI mode.

---

## Honest Scope & Roadmap

`punkOS 0.4` is an **ultra-minimal, single-address-space bare-metal UEFI operating system** (~119 KB) with real graphics, FAT32 storage, and raw TCP/IP networking — it is **not** a POSIX/Debian drop-in replacement (it does not yet implement preemptive multi-process virtual memory, ELF userland loading, TLS/HTTPS, or PCIe Wi-Fi/NVMe drivers outside UEFI protocols).

**Next milestones (`0.4+`):**
- Native xHCI / NVMe / VirtIO-net drivers beyond UEFI Boot Services
- TLS 1.3 handshake (`X25519` + `ChaCha20-Poly1305`) inside `os_net.pnk` for bare-metal HTTPS
- Preemptive Ring-3 multitasking & ELF64 `.pnk` app loader from FAT32

## License
Dual-licensed under **MIT** or **Apache-2.0** (same as `punk`).
