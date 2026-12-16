#!/usr/bin/env bash
set -e

BASE_DIR="$(pwd)"
SRC_D="$BASE_DIR/mnt_d~"
SRC_C="$BASE_DIR/mnt_c"
DST="$BASE_DIR/extracted"

echo "[*] Working directory: $BASE_DIR"

if [ ! -d "$SRC_D" ]; then
    echo "[-] ERROR: $SRC_D does not exist! Make sure mnt_d is mounted in the current directory."
    exit 1
fi

mkdir -p "$DST"/{documents,desktop,pictures,downloads,browser_opera,discord,registry,c_drive/system_hives,c_drive/user_db,c_drive/event_logs,evidence_hashes}

# 1. Drive D User Folders
echo "[*] Copying D: user directories..."
[ -d "$SRC_D/Documents" ] && cp -rv "$SRC_D/Documents/"* "$DST/documents/" 2>/dev/null || true
[ -d "$SRC_D/Desktop" ] && cp -rv "$SRC_D/Desktop/"* "$DST/desktop/" 2>/dev/null || true
[ -d "$SRC_D/Pictures" ] && cp -rv "$SRC_D/Pictures/"* "$DST/pictures/" 2>/dev/null || true
[ -d "$SRC_D/Downloads" ] && cp -rv "$SRC_D/Downloads/"* "$DST/downloads/" 2>/dev/null || true

# 2. Drive D Registry Hive
echo "[*] Copying Johnny's NTUSER.DAT..."
[ -f "$SRC_D/NTUSER.DAT" ] && cp -v "$SRC_D/NTUSER.DAT" "$DST/registry/NTUSER_johnny.DAT" || true
[ -f "$SRC_D/ntuser.dat.LOG1" ] && cp -v "$SRC_D/ntuser.dat.LOG1" "$DST/registry/" || true
[ -f "$SRC_D/ntuser.dat.LOG2" ] && cp -v "$SRC_D/ntuser.dat.LOG2" "$DST/registry/" || true

# 3. Drive D AppData (Opera & Discord)
echo "[*] Copying Opera and Discord profile data..."
if [ -d "$SRC_D/AppData/Roaming/Opera Software" ]; then
    mkdir -p "$DST/browser_opera/Roaming"
    cp -rv "$SRC_D/AppData/Roaming/Opera Software/"* "$DST/browser_opera/Roaming/" || true
fi
if [ -d "$SRC_D/AppData/Local/Opera Software" ]; then
    mkdir -p "$DST/browser_opera/Local"
    cp -rv "$SRC_D/AppData/Local/Opera Software/"* "$DST/browser_opera/Local/" || true
fi

if [ -d "$SRC_D/AppData/Roaming/discord" ]; then
    mkdir -p "$DST/discord/Roaming"
    cp -rv "$SRC_D/AppData/Roaming/discord/"* "$DST/discord/Roaming/" || true
fi

# 4. Drive C System Hives & Databases
echo "[*] Copying C: Registry hives and event logs..."
if [ -d "$SRC_C/Windows/System32/config" ]; then
    for hive in SAM SYSTEM SECURITY SOFTWARE DEFAULT; do
        [ -f "$SRC_C/Windows/System32/config/$hive" ] && cp -v "$SRC_C/Windows/System32/config/$hive" "$DST/c_drive/system_hives/" || true
    done
fi

if [ -f "$SRC_C~/NTUSER.DAT" ]; then
    cp -v "$SRC_C~/NTUSER.DAT" "$DST/c_drive/user_db/NTUSER_Administrator.DAT" || true
fi

if [ -d "$SRC_C/Windows/System32/winevt/Logs" ]; then
    for log in Security.evtx System.evtx Application.evtx; do
        [ -f "$SRC_C/Windows/System32/winevt/Logs/$log" ] && cp -v "$SRC_C/Windows/System32/winevt/Logs/$log" "$DST/c_drive/event_logs/" || true
    done
fi

# 5. Hashing
echo "[*] Hashing extracted files..."
cd "$DST"
find . -type f ! -name "manifest_sha256.txt" -exec sha256sum {} + > "$DST/evidence_hashes/manifest_sha256.txt"

echo "[+] Done. Summary of extracted files:"
tree -L 2 "$DST"
