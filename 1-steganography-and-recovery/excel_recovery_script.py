import argparse
import sys
import numpy as np
from PIL import Image


def curling_number(seq):
    n = len(seq)
    best_k = 1
    for l in range(1, n + 1):
        k = 1
        while True:
            start_prev = n - l * (k + 1)
            if start_prev < 0:
                break
            if seq[start_prev:n - l * k] == seq[n - l:n]:
                k += 1
            else:
                break
        if k > best_k:
            best_k = k
    return best_k


def gijswijt_sequence(n_terms):
    seq = [1]
    while len(seq) < n_terms:
        seq.append(curling_number(seq))
    return seq


def extract_raw_bytes(img_path, period=500, n_bytes_needed=None, offset=0):
    img = Image.open(img_path).convert("RGB")
    arr = np.array(img)
    flat = arr.reshape(-1)

    terms = gijswijt_sequence(period)

    if n_bytes_needed is None:
        n_bytes_needed = 8 + 2000
    n_bits_needed = n_bytes_needed * 8

    idx = offset % len(flat)
    bits = []
    t = 0
    while len(bits) < n_bits_needed:
        step = terms[t % period]
        idx = (idx + step) % len(flat)
        bit = int(flat[idx]) & 1
        bits.append(bit)
        t += 1

    raw_bytes = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for b in bits[i:i + 8]:
            byte = (byte << 1) | b
        raw_bytes.append(byte)

    return bytes(raw_bytes)


def decode_payload(raw_bytes):
    header_raw = raw_bytes[:8]
    length_16 = int.from_bytes(header_raw[6:8], byteorder="big")
    payload_len = length_16 // 2

    payload_raw = raw_bytes[8:8 + payload_len]
    payload = bytes(b // 2 for b in payload_raw)

    return header_raw, payload_len, payload


ANCHORS = [
    b"import pickle",
    b"SentenceTransformer",
]


def search_offset(img_path, period=500, max_search_bytes=200):
    img = Image.open(img_path).convert("RGB")
    arr = np.array(img)
    flat = arr.reshape(-1)
    terms = gijswijt_sequence(period)

    for offset in range(period):
        idx = offset % len(flat)
        bits = []
        t = 0
        n_bits_needed = max_search_bytes * 8
        while len(bits) < n_bits_needed:
            step = terms[t % period]
            idx = (idx + step) % len(flat)
            bit = int(flat[idx]) & 1
            bits.append(bit)
            t += 1

        raw_bytes = bytearray()
        for i in range(0, len(bits) - 7, 8):
            byte = 0
            for b in bits[i:i + 8]:
                byte = (byte << 1) | b
            raw_bytes.append(byte)

        real_bytes = bytes(b // 2 for b in raw_bytes[8:])

        for anchor in ANCHORS:
            if anchor in real_bytes:
                print(f"[offset {offset}] anchor encontrado: {anchor!r}")
                return offset

    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--period", type=int, default=500)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--search", action="store_true")
    ap.add_argument("--out", default="segredo_extraido.py")
    args = ap.parse_args()

    offset = args.offset
    if args.search:
        found = search_offset(args.image, period=args.period)
        if found is None:
            print("Nenhum offset encontrado com os anchors conhecidos.")
            sys.exit(1)
        offset = found

    raw = extract_raw_bytes(args.image, period=args.period, offset=offset)
    header, payload_len, payload = decode_payload(raw)

    print("Cabeçalho (8 bytes crus, hex):", header.hex())
    print("Tamanho do payload declarado:", payload_len)
    print("Bytes extraídos:", len(payload))

    try:
        text = payload.decode("utf-8")
        printable_ratio = sum(c.isprintable() or c in "\n\t" for c in text) / len(text)
        print(f"Ratio de caracteres imprimíveis: {printable_ratio:.2%}")
    except UnicodeDecodeError:
        text = None
        print("AVISO: payload não é UTF-8 válido com estes parâmetros.")

    with open(args.out, "wb") as f:
        f.write(payload)
    print(f"Payload guardado em: {args.out}")

    if text is not None:
        try:
            import ast
            ast.parse(text)
            print("✔ ast.parse() confirma: é Python válido.")
        except SyntaxError as e:
            print("✘ ast.parse() falhou:", e)


if __name__ == "__main__":
    main()
