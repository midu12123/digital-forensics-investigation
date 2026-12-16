import hashlib

# Forensic clues resolved from the evidence:
clues = [
    "johnny-pc",       # 1) My laptop's name (Registry ComputerName)
    "elliot",          # 2) The guy on my wallpaper. First name (Elliot Alderson)
    "sealed",          # 3) The reason of JJK picture (Gojo was sealed at Shibuya)
    "fsociety",        # 4) My windows password (LSA DefaultPassword)
    "maria pimenta",   # 5) Mom's photo restaurant at Fabrica da Polvora
]

# Join clues with '-' in lowercase
joined_string = "-".join(clues).lower()

# Calculate SHA-256 hash
password_hash = hashlib.sha256(joined_string.encode("utf-8")).hexdigest()

print(f"Plaintext input : {joined_string}")
