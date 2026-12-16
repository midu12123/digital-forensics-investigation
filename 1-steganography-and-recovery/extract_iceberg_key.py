import sys
import subprocess
import json
import jpeglib

jpeg_file = "gta_v_iceberg_unexplained.jpg"
print(f"[*] A carregar coeficientes DCT de '{jpeg_file}'...")
im = jpeglib.read_dct(jpeg_file)

# Matriz padrão de varredura Zig-Zag JPEG 8x8 (64 posições)
ZIGZAG = [
    (0,0), (0,1), (1,0), (2,0), (1,1), (0,2), (0,3), (1,2),
    (2,1), (3,0), (4,0), (3,1), (2,2), (1,3), (0,4), (0,5),
    (1,4), (2,3), (3,2), (4,1), (5,0), (6,0), (5,1), (4,2),
    (3,3), (2,4), (1,5), (0,6), (0,7), (1,6), (2,5), (3,4),
    (4,3), (5,2), (6,1), (7,0), (7,1), (6,2), (5,3), (4,4),
    (3,5), (2,6), (1,7), (2,7), (3,6), (4,5), (5,4), (6,3),
    (7,2), (7,3), (6,4), (5,5), (4,6), (3,7), (4,7), (5,6),
    (6,5), (7,4), (7,5), (6,6), (5,7), (6,7), (7,6), (7,7)
]

def bits_to_bytes_msb(bits):
    arr = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for b in range(8):
            byte = (byte << 1) | bits[i + b]
        arr.append(byte)
    return bytes(arr)

def bits_to_bytes_lsb(bits):
    arr = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for b in range(8):
            byte |= (bits[i + b] << b)
        arr.append(byte)
    return bytes(arr)

# Testar canais: apenas Luminância (Y) ou todos os componentes (Y, Cb, Cr)
channels_to_test = [
    ("Luminância (Canal Y)", [im.Y]),
    ("Todos os Canais (Y, Cb, Cr)", [im.Y, im.Cb, im.Cr])
]

found = False

for chan_label, channels in channels_to_test:
    bits = []
    
    # Extração de bits nos coeficientes AC em ziguezague com |coeff| > 1
    if len(channels) == 1:
        comp = channels[0]
        for by in range(comp.shape[0]):
            for bx in range(comp.shape[1]):
                block = comp[by, bx]
                for y, x in ZIGZAG[1:]:  # Ignora o DC (índice 0)
                    coeff = int(block[y, x])
                    if abs(coeff) > 1:
                        bits.append(coeff & 1)
    else:
        # Intercalado por bloco entre componentes
        n_by, n_bx = channels[0].shape[0], channels[0].shape[1]
        for by in range(n_by):
            for bx in range(n_bx):
                for comp in channels:
                    if by < comp.shape[0] and bx < comp.shape[1]:
                        block = comp[by, bx]
                        for y, x in ZIGZAG[1:]:
                            coeff = int(block[y, x])
                            if abs(coeff) > 1:
                                bits.append(coeff & 1)

    print(f"[*] {chan_label}: {len(bits)} bits qualificados extraídos.")

    for order_name, conv_func in [("MSB-first", bits_to_bytes_msb), ("LSB-first", bits_to_bytes_lsb)]:
        raw_bytes = conv_func(bits)
        
        # Procurar pela estrutura JSON da conta de serviço Google Cloud
        for marker in [b'{"type": "service_account"', b'{"type":"service_account"', b'"private_key"']:
            pos = raw_bytes.find(marker)
            if pos != -1:
                print(f"\n[+] >>> CHAVE GCP LOCALIZADA! ({chan_label}, {order_name}) no offset {pos} <<<")
                
                # Isolar o bloco JSON delimitado
                start = pos
                end = raw_bytes.find(b"}", start + 100)
                # Encontrar a chaveta de fecho correspondente
                depth = 0
                real_end = -1
                for idx in range(start, min(start + 4096, len(raw_bytes))):
                    if raw_bytes[idx:idx+1] == b"{":
                        depth += 1
                    elif raw_bytes[idx:idx+1] == b"}":
                        depth -= 1
                        if depth == 0:
                            real_end = idx + 1
                            break
                
                if real_end != -1:
                    json_data = raw_bytes[start:real_end]
                else:
                    json_data = raw_bytes[start:start+2500]

                with open("armando_sacos_gcp_key.json", "wb") as f_out:
                    f_out.write(json_data)
                
                print("[+] Ficheiro gravado com sucesso: 'armando_sacos_gcp_key.json'")
                
                try:
                    parsed = json.loads(json_data.decode("utf-8", errors="ignore"))
                    print("\n--- Estrutura da Credencial GCP Recuperada ---")
                    print(f"  Tipo: {parsed.get('type')}")
                    print(f"  Project ID: {parsed.get('project_id')}")
                    print(f"  Client Email: {parsed.get('client_email')}")
                    print(f"  Private Key ID: {parsed.get('private_key_id')}")
                    print("  Private Key: [CHAVE PRIVADA RSA RECUPERADA E PRESERVADA]")
                except Exception:
                    print("\n--- Conteúdo Bruto Inicial ---")
                    print(json_data[:400].decode("utf-8", errors="replace"))

                found = True
                break
        if found:
            break
    if found:
        break

if not found:
    print("[-] Padrão JSON direto não localizado no início dos buffers. A verificar strings...")
    data = bits_to_bytes_msb(bits)
    import re
    matches = re.findall(rb"[A-Za-z0-9_\-\.]{8,}", data)
    print("Amostra de strings extraídas:", [m.decode() for m in matches[:15]])
