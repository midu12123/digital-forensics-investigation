# Digital forensics: the "Operation Deep Fish" investigation

Scripts and methodology from a multi-stage forensic investigation, done for the **Cyber-Security Forensics** course of the MSc at Instituto Superior Técnico (IST), 2026/2027. Group project.

The case is **fictional** and was created by the lecturers, who change it every year. It started from a phishing page and a set of hidden files, and the goal was to reconstruct what happened from digital evidence: memory and disk images, network captures and multimedia files.

> **This repository does not contain the case evidence.** The memory and disk images, the network captures, the scenario files and the reports were left out, as were the recovered credentials and keys. Only the scripts and the methodology notes are here. The scripts need the original evidence to run.

## 1. Steganography and file recovery

[`1-steganography-and-recovery/`](1-steganography-and-recovery)

| Script | Technique |
|---|---|
| `extract_lsb_video.py` | Extracts data hidden in the **least significant bits (LSB)** of fixed pixels in each frame of a video, with a length header in the first frame |
| `extract_iceberg_key.py` | Steganography in the **frequency domain**: reads the **DCT coefficients** of a JPEG (zig-zag order) to recover a hidden key |
| `decode_webp_delays.py` + `extract_frame_delays.sh` | Data encoded in the **frame delays** of an animated WebP (differences modulo 256) |
| `excel_recovery_*.py` | Rebuilds an image hidden in the numeric values of a spreadsheet (CIELAB → RGB colour space), with detection of repeated patterns |
| `blank_recovery.sh` | Recovers a PNG whose magic bytes were wiped (header analysis with `hexdump` and repair with `dd`) |
| `generate_wordlists.py` | Builds password-cracking wordlists from recovered subtitles |

## 2. Memory and disk forensics

[`2-memory-and-disk/`](2-memory-and-disk)

- **RAM of a Windows laptop with Volatility 3** ([`commands.log`](2-memory-and-disk/commands.log)): `pslist`/`pstree`/`psscan`, command lines, network (`netscan`), registry hives (computer name, time zone, wallpaper), `hashdump` and `lsadump`, and extraction of the **BitLocker keys (FVEK)** from memory.
- **BitLocker-encrypted disk**, opened with **Dislocker** using the extracted keys, followed by artefact extraction: SAM/SYSTEM/SECURITY hives, `NTUSER.DAT`, browser history (SQLite), Discord data and logs (`copy_and_unmount.sh`, `fix_and_extract.sh`, `parse_browsers_and_chat.sh`).
- **`recyclebin.py`**: parser for Windows 10/11 Recycle Bin metadata (`$I` records), giving the original path, size and deletion time.
- **`match_carved.py`**: matches carved files against a list of known **SHA-256 hashes**.
- **`pass.py`**: builds a password from clues found in the evidence.

## 3. Network forensics

[`3-network/`](3-network)

- Analysis of a multi-week capture with **Wireshark/tshark**, including **TLS decryption with the keylog file** and TLS on non-standard ports (`-d tcp.port==8080,tls`).
- Reconstruction, from the decrypted traffic, of a **phishing email** (STARTTLS session), **chat messages** (Discord and Mattermost) and **transferred files** (HTTP/2), verified by SHA-256 against files from earlier stages.
- Mapping of IP addresses to workstations and a timeline of activity.
- [`methodology.md`](3-network/methodology.md) has the analysis notes (in Portuguese) and [`commands.log`](3-network/commands.log) every command used. [`rebuild_conversation.py`](3-network/rebuild_conversation.py) rebuilds Mattermost conversations from the API's JSON responses, merging duplicates and sorting by channel and time.

## Tools

Volatility 3 · Dislocker · The Sleuth Kit · Wireshark/tshark · SQLite · John the Ripper · Python (Pillow, NumPy, scikit-image, openpyxl, jpeglib) · `hexdump`/`dd`/`shasum`

## Methodology

Every piece of evidence was recorded with its **SHA-256** (chain of custody). All commands were logged with the time they were run, so the analysis can be repeated. The results of each stage were brought together in a timeline and a forensic report.
