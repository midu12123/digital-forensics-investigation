import re, itertools

with open("subtitles_recovered.srt", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

# Extrair apenas linhas de texto de diálogo
raw_lines = []
for line in text.splitlines():
    line = line.strip()
    if line and not line.isdigit() and "-->" not in line:
        # Remover tags de áudio/personagem como [MUSIC] ou <font...>
        clean = re.sub(r"\[.?\]|\<.?\>", "", line).strip()
        if clean:
            raw_lines.append(clean)

phrases = set()

# 1. Linhas individuais e variações de maiúsculas/minúsculas
for l in raw_lines:
    phrases.add(l)
    phrases.add(l.lower())
    phrases.add(l.upper())
    phrases.add(l.title())
    
    # Sem pontuação
    no_punct = re.sub(r"[^\w\s]", "", l)
    phrases.add(no_punct)
    phrases.add(no_punct.lower())
    
    # Sem espaços
    no_space = re.sub(r"\s+", "", no_punct)
    phrases.add(no_space)
    phrases.add(no_space.lower())
    
    # Com underscores/hífens
    phrases.add(re.sub(r"\s+", "_", no_punct.strip()))
    phrases.add(re.sub(r"\s+", "-", no_punct.strip()))

# 2. Junção de 2 a 4 linhas consecutivas (frases longas divididas no SRT)
for n in range(2, 5):
    for i in range(len(raw_lines) - n + 1):
        group = raw_lines[i:i+n]
        
        joined_space = " ".join(group)
        joined_clean = re.sub(r"[^\w\s]", "", joined_space)
        
        phrases.add(joined_space)
        phrases.add(joined_space.lower())
        phrases.add(joined_clean)
        phrases.add(joined_clean.lower())
        phrases.add(re.sub(r"\s+", "", joined_clean))
        phrases.add(re.sub(r"\s+", "_", joined_clean.strip()))

# 3. N-grams de palavras (combinações de 2 a 6 palavras seguidas)
all_words = re.findall(r"\b\w+\b", " ".join(raw_lines))
for n in range(2, 7):
    for i in range(len(all_words) - n + 1):
        gram = all_words[i:i+n]
        phrases.add(" ".join(gram))
        phrases.add(" ".join(gram).lower())
        phrases.add("".join(gram))
        phrases.add("".join(gram).lower())
        phrases.add("_".join(gram))
        phrases.add("_".join(gram).lower())

with open("dict_srt_advanced.txt", "w", encoding="utf-8") as f:
    for p in sorted(phrases):
        if len(p) >= 3:
            f.write(p + "\n")
