#!/usr/bin/env python3
"""
Extrator de esteganografia LSB (bit menos significativo) em vídeo.

A técnica: em 32 pixels fixos por frame (grelha 4 linhas x 8 colunas),
o bit menos significativo de cada canal de cor (R, G, B) foi alterado
para codificar dados escondidos. Cada grupo de 32 bits = 4 bytes.

- No frame 0, o canal G contém um cabeçalho: o comprimento total (em
  bytes) dos dados escondidos, como inteiro de 32 bits big-endian.
  O canal B do frame 0 já é o início dos dados reais (ex.: assinatura
  de ficheiro tipo 'RIFF' de um .webp).
- Nos frames seguintes, os 3 canais dão 12 bytes de dados por frame.
- Para quando o comprimento total esperado é atingido.

Requisitos:
    pip install numpy pillow
    ffmpeg tem de estar instalado e acessível no PATH.
"""

import subprocess
import numpy as np
import time
import os
import argparse
from PIL import Image


def build_bit_indices(width, height, ys, xs):
    """Calcula os índices, no buffer rgb24 achatado, dos bits R/G/B de cada ponto da grelha."""
    r_indices = np.array([(y * width + x) * 3 + 0 for y in ys for x in xs], dtype=np.int32)
    g_indices = np.array([(y * width + x) * 3 + 1 for y in ys for x in xs], dtype=np.int32)
    b_indices = np.array([(y * width + x) * 3 + 2 for y in ys for x in xs], dtype=np.int32)
    return r_indices, g_indices, b_indices


def extract(video_path, out_dir, width, height, ys, xs, rows, cols, progress_every=5000):
    os.makedirs(out_dir, exist_ok=True)
    output_file = os.path.join(out_dir, "extracted.webp")

    frame_len = width * height * 3
    r_indices, g_indices, b_indices = build_bit_indices(width, height, ys, xs)

    print(f"A iniciar o ffmpeg para extrair dados escondidos de {video_path}...")
    cmd = [
        "ffmpeg", "-i", video_path,
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-"
    ]

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    data = bytearray()
    frame_count = 0
    total_len = None
    t0 = time.time()

    try:
        while True:
            buf = proc.stdout.read(frame_len)
            if not buf or len(buf) < frame_len:
                print(f"Fim do stream de vídeo atingido no frame {frame_count}.")
                break

            arr = np.frombuffer(buf, dtype=np.uint8)

            r_bytes = bytes(np.packbits(arr[r_indices].reshape(rows, cols) & 1, axis=1).flatten())
            g_bytes = bytes(np.packbits(arr[g_indices].reshape(rows, cols) & 1, axis=1).flatten())
            b_bytes = bytes(np.packbits(arr[b_indices].reshape(rows, cols) & 1, axis=1).flatten())

            if frame_count == 0:
                total_len = int.from_bytes(g_bytes, "big")
                print(f"Cabeçalho do frame 0: comprimento total esperado = {total_len} bytes")
                data.extend(b_bytes)  # canal B do frame 0 já é início dos dados (ex.: 'RIFF')
            else:
                data.extend(r_bytes)
                data.extend(g_bytes)
                data.extend(b_bytes)

            frame_count += 1

            if total_len and len(data) >= total_len:
                print(f"Extraídos todos os {len(data)} / {total_len} bytes no frame {frame_count}!")
                break

            if frame_count % progress_every == 0:
                elapsed = time.time() - t0
                fps = frame_count / elapsed if elapsed > 0 else 0
                print(f"Processados {frame_count} frames... "
                      f"({len(data)}/{total_len} bytes, {fps:.1f} fps)")
    finally:
        proc.stdout.close()
        proc.kill()

    final_data = bytes(data[:total_len]) if total_len else bytes(data)

    with open(output_file, "wb") as f:
        f.write(final_data)

    elapsed = time.time() - t0
    print(f"Extraídos com sucesso {len(final_data)} bytes para {output_file} em {elapsed:.2f}s!")

    # Valida com PIL e converte para PNG para facilitar a visualização
    try:
        img = Image.open(output_file)
        print(f"Imagem aberta com sucesso: format={img.format}, size={img.size}, mode={img.mode}")
        png_path = os.path.join(out_dir, "extracted.png")
        img.save(png_path)
        print(f"Convertida e guardada em {png_path}")
    except Exception as e:
        print(f"Erro ao validar a imagem: {e}")
        print("Os bytes extraídos foram guardados na mesma em extracted.webp para inspeção manual "
              "(ex.: 'file extracted.webp', ou abrir em editor hexadecimal).")


def main():
    parser = argparse.ArgumentParser(description="Extrai dados escondidos via LSB steganography de um vídeo.")
    parser.add_argument("video", nargs="?",
                         default="video_completo.mkv",
                         help="Caminho para o ficheiro de vídeo (default: video_completo.mkv)")
    parser.add_argument("--out-dir", default="./output",
                         help="Diretório de saída (default: ./output)")
    parser.add_argument("--width", type=int, default=854, help="Largura do vídeo (default: 854)")
    parser.add_argument("--height", type=int, default=480, help="Altura do vídeo (default: 480)")
    args = parser.parse_args()

    # Grelha 4 linhas x 8 colunas (32 pontos), coordenadas confirmadas para 854x480
    ys = [60, 180, 300, 420]
    xs = [53, 159, 266, 373, 480, 586, 693, 800]

    extract(
        video_path=args.video,
        out_dir=args.out_dir,
        width=args.width,
        height=args.height,
        ys=ys,
        xs=xs,
        rows=4,
        cols=8,
    )


if __name__ == "__main__":
    main()
