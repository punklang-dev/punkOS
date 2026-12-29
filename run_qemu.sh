#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PUNK_BIN="${PUNK_BIN:-punk}"
if command -v "$PUNK_BIN" >/dev/null 2>&1; then
  mkdir -p EFI/BOOT
  "$PUNK_BIN" --target=uefi punkos.pnk EFI/BOOT/BOOTX64.EFI
fi
echo "=== Booting punkOS 0.2 in QEMU + OVMF UEFI ==="
qemu-system-x86_64 \
  -bios /usr/share/qemu/OVMF.fd \
  -m 256M \
  -drive format=raw,file=fat:rw:. \
  -device qemu-xhci \
  -device usb-tablet \
  -device usb-mouse \
  -device usb-kbd \
  -netdev user,id=n0 \
  -device e1000,netdev=n0
