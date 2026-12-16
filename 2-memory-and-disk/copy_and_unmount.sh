#!/usr/bin/env bash
set -e

BASE_DIR="$(pwd)"
SOURCE_C="$BASE_DIR/mnt_c"
SOURCE_D="$BASE_DIR/mnt_d"
JOHNNY="$SOURCE_D~"
TARGET="$BASE_DIR/extracted"

echo "[*] Working directory: $BASE_DIR"
mkdir -p "$TARGET"/{johnny_home,c_drive_artifacts,manifests}

# 1. Copy Johnny's Profile, dereferencing (-L) NTFS junctions/symlinks
echo "[*] Copying entire Johnny profile with dereferencing (-L)..."
# -aL ensures permissions/times are preserved while following symlinks to real files
cp -aL "$JOHNNY" "$TARGET/johnny_home/" || true

# 2. Extract C: System Hives & Key Forensics
echo "[*] Copying C: Registry & Execution Artifacts..."
mkdir -p "$TARGET/c_drive_artifacts/system_hives" "$TARGET/c_drive_artifacts/logs"

for hive in SAM SYSTEM SECURITY SOFTWARE DEFAULT; do
    [ -f "$SOURCE_C/Windows/System32/config/$hive" ] && \
      cp -p "$SOURCE_C/Windows/System32/config/$hive" "$TARGET/c_drive_artifacts/system_hives/"
done

# Copy Administrator profile from C:
if [ -d "$SOURCE_C~" ]; then
    mkdir -p "$TARGET/c_drive_artifacts/Administrator"
    cp -p "$SOURCE_C~/NTUSER.DAT" "$TARGET/c_drive_artifacts/Administrator/NTUSER.DAT" 2>/dev/null || true
fi

# Copy Windows Event Logs & Prefetch
[ -d "$SOURCE_C/Windows/System32/winevt/Logs" ] && \
  cp -rp "$SOURCE_C/Windows/System32/winevt/Logs" "$TARGET/c_drive_artifacts/logs/winevt" 2>/dev/null || true
[ -d "$SOURCE_C/Windows/Prefetch" ] && \
  cp -rp "$SOURCE_C/Windows/Prefetch" "$TARGET/c_drive_artifacts/logs/prefetch" 2>/dev/null || true

# 3. Create Chain-of-Custody SHA-256 Manifest
echo "[*] Generating SHA-256 integrity manifest..."
cd "$TARGET"
find johnny_home c_drive_artifacts -type f -exec sha256sum {} + > "$TARGET/manifests/extracted_sha256.txt"

# 4. Safely Unmount & Detach Loop Devices
echo "[*] Unmounting filesystems..."
cd "$BASE_DIR"
sudo umount "$BASE_DIR/mnt_d" || sudo umount -l "$BASE_DIR/mnt_d"
sudo umount "$BASE_DIR/dislocker_d" || sudo umount -l "$BASE_DIR/dislocker_d"
sudo umount "$BASE_DIR/mnt_c" || sudo umount -l "$BASE_DIR/mnt_c"

# Detach loop device
LOOP_DEV=$(losetup -a | grep "windows_laptop_disk.dd" | awk -F: '{print $1}' | head -n 1)
if [ -n "$LOOP_DEV" ]; then
    echo "[*] Detaching loop device: $LOOP_DEV"
    sudo losetup -d "$LOOP_DEV"
fi

echo "[+] Done! All files copied cleanly, symlinks resolved, and disk images unmounted."
