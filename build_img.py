#!/usr/bin/env python3
"""
build_img.py — Pure-Python Bootable UEFI FAT32 Disk Image Builder for punkOS 0.5
Zero external dependencies (no mkfs.vfat, no mtools, no root required).
Produces a 100% spec-compliant MBR + EFI System Partition (0xEF, FAT32) image
that boots directly in QEMU+OVMF and on real x86-64 UEFI PCs when flashed to USB.
"""
import os
import struct
import sys

SECTOR_SIZE = 512
PART_START_LBA = 2048           # 1 MiB aligned
RESERVED_SECTORS = 32
NUM_FATS = 2
DATA_CLUSTERS = 66000           # Strictly > 65525 for spec-compliant FAT32
SECTORS_PER_FAT = ((DATA_CLUSTERS + 2) * 4 + SECTOR_SIZE - 1) // SECTOR_SIZE
PART_SECTORS = RESERVED_SECTORS + NUM_FATS * SECTORS_PER_FAT + DATA_CLUSTERS
TOTAL_SECTORS = PART_START_LBA + PART_SECTORS


def make_83_name(name: str) -> bytes:
    base, dot, ext = name.upper().partition(".")
    base = base[:8].ljust(8, " ")
    ext = ext[:3].ljust(3, " ")
    return (base + ext).encode("ascii")


def make_dir_entry(name83: bytes, attr: int, first_cluster: int, size: int) -> bytes:
    hi = (first_cluster >> 16) & 0xFFFF
    lo = first_cluster & 0xFFFF
    return struct.pack(
        "<11sBBBHHHHHHHL",
        name83,
        attr,
        0,          # NTRes
        0,          # CrtTimeTenth
        0x0000,     # CrtTime
        0x599E,     # CrtDate (2024-12-30)
        0x599E,     # LstAccDate
        hi,
        0x0000,     # WrtTime
        0x599E,     # WrtDate
        lo,
        size,
    )


def build_image(out_path: str, efi_path: str, root_files: list[tuple[str, str]]) -> None:
    if not os.path.isfile(efi_path):
        sys.exit(f"ERROR: EFI binary not found: {efi_path}")

    img = bytearray(TOTAL_SECTORS * SECTOR_SIZE)

    # 1. Protective/Standard MBR with single EFI System Partition (type 0xEF)
    part_entry = struct.pack(
        "<BBBBBBBBII",
        0x80,       # bootable
        0x00, 0x02, 0x00,
        0xEF,       # EFI System Partition
        0xFE, 0xFF, 0xFF,
        PART_START_LBA,
        PART_SECTORS,
    )
    img[446:462] = part_entry
    img[510:512] = b"\x55\xAA"

    part_off = PART_START_LBA * SECTOR_SIZE

    # 2. FAT32 Boot Sector (BPB)
    bpb = bytearray(512)
    bpb[0:3] = b"\xEB\x58\x90"
    bpb[3:11] = b"PUNKOS05"
    struct.pack_into("<H", bpb, 11, SECTOR_SIZE)
    bpb[13] = 1                                  # 1 sector per cluster (512 B)
    struct.pack_into("<H", bpb, 14, RESERVED_SECTORS)
    bpb[16] = NUM_FATS
    struct.pack_into("<H", bpb, 17, 0)           # RootEntCnt (0 for FAT32)
    struct.pack_into("<H", bpb, 19, 0)           # TotSec16 (0 for FAT32)
    bpb[21] = 0xF8                               # Fixed disk
    struct.pack_into("<H", bpb, 22, 0)           # FATSz16
    struct.pack_into("<H", bpb, 24, 63)          # SecPerTrk
    struct.pack_into("<H", bpb, 26, 255)         # NumHeads
    struct.pack_into("<I", bpb, 28, PART_START_LBA)
    struct.pack_into("<I", bpb, 32, PART_SECTORS)
    struct.pack_into("<I", bpb, 36, SECTORS_PER_FAT)
    struct.pack_into("<H", bpb, 40, 0)           # ExtFlags
    struct.pack_into("<H", bpb, 42, 0)           # FSVer
    struct.pack_into("<I", bpb, 44, 2)           # RootClus = 2
    struct.pack_into("<H", bpb, 48, 1)           # FSInfo sector = 1
    struct.pack_into("<H", bpb, 50, 6)           # BkBootSec = 6
    bpb[64] = 0x80                               # DrvNum
    bpb[66] = 0x29                               # BootSig
    struct.pack_into("<I", bpb, 67, 0x50554E4B)  # VolID ("PUNK")
    bpb[71:82] = b"PUNKOS_EFI "
    bpb[82:90] = b"FAT32   "
    bpb[510:512] = b"\x55\xAA"

    img[part_off : part_off + 512] = bpb
    img[part_off + 6 * 512 : part_off + 7 * 512] = bpb

    # Cluster allocator (cluster 2 = root dir, 3 = /EFI, 4 = /EFI/BOOT)
    fat = [0] * (DATA_CLUSTERS + 2)
    fat[0] = 0x0FFFFFF8
    fat[1] = 0x0FFFFFFF
    next_cluster = 5

    data_off = part_off + (RESERVED_SECTORS + NUM_FATS * SECTORS_PER_FAT) * SECTOR_SIZE

    def write_cluster(clus: int, data: bytes) -> None:
        off = data_off + (clus - 2) * SECTOR_SIZE
        img[off : off + len(data)] = data

    def alloc_file(data: bytes) -> int:
        nonlocal next_cluster
        if len(data) == 0:
            return 0
        start = next_cluster
        n_clus = (len(data) + SECTOR_SIZE - 1) // SECTOR_SIZE
        for i in range(n_clus):
            c = start + i
            chunk = data[i * SECTOR_SIZE : (i + 1) * SECTOR_SIZE]
            write_cluster(c, chunk)
            fat[c] = (c + 1) if (i + 1 < n_clus) else 0x0FFFFFFF
        next_cluster += n_clus
        return start

    # Allocate BOOTX64.EFI inside /EFI/BOOT
    with open(efi_path, "rb") as f:
        efi_bytes = f.read()
    efi_clus = alloc_file(efi_bytes)

    # /EFI/BOOT directory (cluster 4)
    fat[4] = 0x0FFFFFFF
    boot_dir = bytearray()
    boot_dir += make_dir_entry(b".          ", 0x10, 4, 0)
    boot_dir += make_dir_entry(b"..         ", 0x10, 3, 0)
    boot_dir += make_dir_entry(make_83_name("BOOTX64.EFI"), 0x20, efi_clus, len(efi_bytes))
    write_cluster(4, bytes(boot_dir))

    # /EFI directory (cluster 3)
    fat[3] = 0x0FFFFFFF
    efi_dir = bytearray()
    efi_dir += make_dir_entry(b".          ", 0x10, 3, 0)
    efi_dir += make_dir_entry(b"..         ", 0x10, 0, 0)
    efi_dir += make_dir_entry(make_83_name("BOOT"), 0x10, 4, 0)
    write_cluster(3, bytes(efi_dir))

    # Root directory (cluster 2)
    fat[2] = 0x0FFFFFFF
    root_dir = bytearray()
    root_dir += make_dir_entry(b"PUNKOS_EFI ", 0x08, 0, 0)  # Volume label
    root_dir += make_dir_entry(make_83_name("EFI"), 0x10, 3, 0)
    for fat_name, host_path in root_files:
        if os.path.isfile(host_path):
            with open(host_path, "rb") as f:
                fdata = f.read()
            fc = alloc_file(fdata)
            root_dir += make_dir_entry(make_83_name(fat_name), 0x20, fc, len(fdata))
    write_cluster(2, bytes(root_dir))

    # 3. FSInfo sector (sector 1)
    fsinfo = bytearray(512)
    struct.pack_into("<I", fsinfo, 0, 0x41615252)
    struct.pack_into("<I", fsinfo, 484, 0x61417272)
    struct.pack_into("<I", fsinfo, 488, DATA_CLUSTERS - (next_cluster - 2))
    struct.pack_into("<I", fsinfo, 492, next_cluster)
    fsinfo[510:512] = b"\x55\xAA"
    img[part_off + 512 : part_off + 1024] = fsinfo

    # 4. Write FAT1 and FAT2
    fat_bytes = struct.pack(f"<{len(fat)}I", *fat)
    fat1_off = part_off + RESERVED_SECTORS * SECTOR_SIZE
    fat2_off = fat1_off + SECTORS_PER_FAT * SECTOR_SIZE
    img[fat1_off : fat1_off + len(fat_bytes)] = fat_bytes
    img[fat2_off : fat2_off + len(fat_bytes)] = fat_bytes

    with open(out_path, "wb") as out:
        out.write(img)

    mb = len(img) / (1024 * 1024)
    print(f"[build_img] Built {out_path} ({mb:.1f} MiB, FAT32 ESP, BOOTX64.EFI={len(efi_bytes)} B)")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "punkOS.img"
    efi = sys.argv[2] if len(sys.argv) > 2 else "EFI/BOOT/BOOTX64.EFI"
    extras = [
        ("WELCOME.TXT", "WELCOME.TXT"),
        ("DEMO.PNK", "DEMO.PNK"),
        ("PUNKFONT.DAT", "PUNKFONT.DAT"),
    ]
    build_image(out, efi, extras)
