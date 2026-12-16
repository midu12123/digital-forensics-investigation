"""Descodifica dados escondidos nos tempos (delays) dos frames de um WebP animado."""
import re

delays = []
for line in open("tempos.txt"):
    if re.match(r"^\s*\d+:", line):
        delays.append(int(line.split()[6]))
    elif line.strip().isdigit():
        delays.append(int(line.strip()))

# delay = 50 + (byte_atual - byte_anterior) mod 256
out = bytearray()
prev = 0
for d in delays:
    prev = (prev + (d - 50)) & 0xFF
    out.append(prev)

tam = int.from_bytes(out[6:8], "big")   # cabeçalho: tamanho declarado
payload = bytes(out[8:])                # texto começa em '{'

# modo binário: grava os bytes exatamente como foram extraídos
open("cow_segredo.txt", "wb").write(payload)

print("frames:", len(delays))
print("tamanho declarado:", tam, "| gravado:", len(payload))
try:
    payload.decode("utf-8")
    print("UTF-8 válido")
except UnicodeDecodeError as e:
    print("não é UTF-8 puro:", e)
