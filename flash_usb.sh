#!/bin/sh
# flash_usb.sh — Safely write punkOS.img to a USB flash drive (UEFI bootable)
set -e

if [ -z "$1" ]; then
    echo "Usage: sudo ./flash_usb.sh /dev/sdX"
    echo ""
    echo "Connected block devices:"
    lsblk -o NAME,SIZE,TYPE,TRAN,MODEL 2>/dev/null || true
    exit 1
fi

DEV="$1"
IMG="${2:-punkOS.img}"

if [ ! -f "$IMG" ]; then
    echo "Image $IMG not found — building it first with build_img.py..."
    python3 build_img.py "$IMG" EFI/BOOT/BOOTX64.EFI
fi

if [ ! -b "$DEV" ]; then
    echo "ERROR: $DEV is not a block device."
    exit 1
fi

echo "WARNING: ALL DATA ON $DEV WILL BE ERASED!"
printf "Type 'PUNKOS' to confirm flashing %s -> %s: " "$IMG" "$DEV"
read -r CONFIRM
if [ "$CONFIRM" != "PUNKOS" ]; then
    echo "Aborted."
    exit 1
fi

umount "${DEV}"* 2>/dev/null || true
dd if="$IMG" of="$DEV" bs=4M status=progress conv=fsync
sync
echo ""
echo "Done! Reboot your PC, open BIOS/UEFI Boot Menu (F12/F11/F8/ESC), disable Secure Boot if enabled, and select your USB drive (UEFI)."
