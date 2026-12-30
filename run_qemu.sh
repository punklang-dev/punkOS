#!/bin/sh
# run_qemu.sh — Compile (if punk is installed) and boot punkOS 0.5 in QEMU + OVMF
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

# Compile if punk compiler is in PATH or sibling directory
if command -v punk >/dev/null 2>&1; then
    mkdir -p EFI/BOOT
    punk --target=uefi punkos.pnk EFI/BOOT/BOOTX64.EFI
elif [ -x "../punk" ]; then
    mkdir -p EFI/BOOT
    ../punk --target=uefi punkos.pnk EFI/BOOT/BOOTX64.EFI
fi

# Find OVMF firmware
OVMF=""
for p in /usr/share/qemu/OVMF.fd /usr/share/ovmf/OVMF.fd /usr/share/OVMF/OVMF_CODE.fd /usr/share/edk2/x64/OVMF.fd; do
    if [ -f "$p" ]; then OVMF="$p"; break; fi
done
if [ -z "$OVMF" ]; then
    echo "ERROR: OVMF UEFI firmware not found. Install 'ovmf' (sudo apt install ovmf qemu-system-x86)."
    exit 1
fi

# Build bootable FAT32 .img if requested via --img, else boot live folder directly
if [ "$1" = "--img" ]; then
    python3 build_img.py punkOS.img EFI/BOOT/BOOTX64.EFI
    DRIVE_ARG="format=raw,file=$DIR/punkOS.img"
else
    DRIVE_ARG="format=raw,file=fat:rw:$DIR"
fi

echo "Booting punkOS 0.5 in QEMU + OVMF ($DRIVE_ARG)..."
echo "Mouse: Seamless 1:1 VMMouse active (zero cursor grab!)"
echo "Shortcuts: F1-F8 open apps | Drag titlebar/bottom-right grip | t theme | ESC power off"
exec qemu-system-x86_64 \
    -bios "$OVMF" \
    -drive "$DRIVE_ARG" \
    -netdev user,id=n0 \
    -device e1000,netdev=n0 \
    -m 256M
