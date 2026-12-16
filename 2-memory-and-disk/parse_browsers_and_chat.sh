#!/usr/bin/env bash
BASE="extracted/johnny_home/johnny/AppData"

echo "=== OPERA SQLITE DATABASES ==="
find "$BASE" -name "History" -o -name "Login Data" -o -name "Bookmarks" 2>/dev/null | while read -r db; do
    echo "[*] Database: $db"
    if [[ "$db" == *"History"* ]]; then
        sqlite3 "$db" "SELECT datetime(last_visit_time/1000000-11644473600, 'unixepoch'), url, title FROM urls ORDER BY last_visit_time DESC LIMIT 40;" 2>/dev/null || true
    fi
done > opera_history_dump.txt

echo "[+] Saved Opera history to opera_history_dump.txt"

echo "=== DISCORD STRINGS & TOKENS ==="
# Search for auth tokens, webhooks, or channel messages in Discord LevelDB / Local Storage
grep -Eaoh "(https://discord\.com/api/webhooks/[0-9]+/[A-Za-z0-9_-]+|mfa\.[A-Za-z0-9_-]{20,}|[\w-]{24}\.[\w-]{6}\.[\w-]{27})" "$BASE/Roaming/discord" 2>/dev/null || true

# Search for project keywords in Discord files
grep -rnEa "fenix|musky|amelia|dpss|sussy" "$BASE/Roaming/discord" 2>/dev/null | head -n 30 || true

