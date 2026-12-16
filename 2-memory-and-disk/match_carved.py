import os
import hashlib

TARGET_HASHES = {
    "76df940819110fc996599a9df24d54c3c55eaab85055cf1306acc2c375ee396b": "f1.png",
    "4cf80e2f2a1321b13e3dece45d0c949de73e5aadc3ca9d1d8e4339b398101110": "f2.json",
    "04be0e12533ede61c718f63b3bedf9888b2914dfe0e437d9c0f1272b24f51707": "amelia.pdf",
    "0a4ac4174b6e68c7e92912c588e67dbf351a332d201c857f592fedb0397d005f": "f4.pdf",
    "27a38aa066b3fe602c9aed0695da0d8146d28eaab3e2a004cd1d0a168356db9d": "f5.py",
    "9e6333a767e936973af82e68ea61023388ce6b5d8697b8652985e186a305f78f": "f6.json",
    "a0fa5c55487cbf9a8e01eeb65d9bdca53770929508508093b475641c3cee1fc3": "f7.diff",
    "5fb499e82ca618def24640a1e6298512646636fae243d928f10ebdbd29e50e10": "f8.webp",
    "23cd980099fab1c0b6993a9d27899f8679ffe42d423d8d51b29c655c0d53bbec": "blank",
    "857f75db04db84340d4efa53061ca26fc7c7e6f65f80899c57f8d65b4c9d5678": "polish_cow.webp",
    "9ddeef450f4307a974d07516519d076429b9bd1a32e192816ae0217cc8139de4": "myzip.zip",
    "5d3b5f08f35c5d812e0f2c36d58c9c4f2a0b844e2e1f8bd5054a9bc54f8471ca": "GrandTheftAutoVITrailer1.mp4",
    "3369cd48df5bb112def25e662398674e89bdeb5df6eaa400c4ba538a9778f218": "ESP32_ADXL345_3Axis_Telemetry.xlsx",
    "7d0f0c05c98fe80513e8e311918298f8539835d960e7270185ed25a5163d173d": "gta_v_iceberg_unexplained.jpg",
    "2b61eecffc5261dcc05d833c64454b42d33f445d3df09095988d0c2dbbc8753d": "dj_cara_after_hours.wav",
    "9de6f912cfaffcb8d68f4c2db39dff1e22994c92e56e8daac70e542caf67b9b7": "[Erai-raws]ShingekinoKyojin-01[720p][DualAudio].mkv"
}

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

search_dir = "forensics/carved_d"
matches = 0

print(f"[*] Scanning {search_dir} for Stage I artifacts...")
for root, _, files in os.walk(search_dir):
    for f in files:
        full_path = os.path.join(root, f)
        try:
            h = sha256_file(full_path)
            if h in TARGET_HASHES:
                print(f"[EXACT MATCH] {TARGET_HASHES[h]} -> {full_path}")
                matches += 1
        except Exception:
            continue

print(f"[*] Scan complete. Found {matches} matching artifacts.")
