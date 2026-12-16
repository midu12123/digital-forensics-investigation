#!/usr/bin/env python3
"""
Windows 10/11 $Recycle.Bin Metadata Parser ($I / $R pairs)
Compatible with Win 10 (19041+) and Win 11 NTFS volumes.
"""

import os
import sys
import struct
from datetime import datetime, timedelta, timezone

def parse_i_record(filepath):
    try:
        with open(filepath, "rb") as f:
            data = f.read()

        if len(data) < 28:
            return None

        # Windows 10/11 format:
        # Offset 0x00: 8 bytes - Header / Version (0x02 for Win 10/11)
        # Offset 0x08: 8 bytes - Original file size in bytes
        # Offset 0x10: 8 bytes - Deleted timestamp (FILETIME in 100ns increments since 1601-01-01)
        # Offset 0x18: 4 bytes - Path character count (Win 10+)
        # Offset 0x1C: Variable - Original file path (UTF-16LE, null-terminated)
        version, file_size, filetime = struct.unpack("<QQQ", data[:24])

        if version != 2:
            # Fallback for Win 7/8 / Vista (Version 1)
            file_size, filetime = struct.unpack("<QQ", data[8:24])
            orig_path = data[24:544].decode("utf-16le", errors="ignore").split("\x00")[0]
        else:
            path_len = struct.unpack("<I", data[24:28])[0]
            orig_path = data[28:28 + (path_len * 2)].decode("utf-16le", errors="ignore").split("\x00")[0]

        # Windows FILETIME to UTC datetime conversion
        del_dt = datetime(1601, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=filetime / 10)
        return {
            "version": version,
            "size": file_size,
            "deleted_utc": del_dt.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "path": orig_path
        }
    except Exception as e:
        return None

def scan_volume_recycle(root_path):
    print(f"[*] Scanning {root_path} for Windows 10/11 Recycle Bin artifacts...")
    found_count = 0
    for root, _, files in os.walk(root_path):
        for f in files:
            if f.startswith("$I"):
                i_file = os.path.join(root, f)
                r_file = os.path.join(root, "$R" + f[2:])
                meta = parse_i_record(i_file)
                if meta:
                    found_count += 1
                    payload_exists = os.path.exists(r_file)
                    print("=" * 60)
                    print(f"Artifact       : {f}")
                    print(f"Original Path  : {meta['path']}")
                    print(f"File Size      : {meta['size']} bytes")
                    print(f"Deleted Time   : {meta['deleted_utc']}")
                    print(f"Data ($R) File : {r_file} (Available: {payload_exists})")
    print("=" * 60)
    print(f"[+] Total deleted items recovered from metadata: {found_count}")

if __name__ == "__main__":
    search_path = sys.argv[1] if len(sys.argv) > 1 else "."
    scan_volume_recycle(search_path)
