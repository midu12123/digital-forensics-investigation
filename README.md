# Forense digital: investigação "Operation Deep Fish"

Scripts e metodologia de uma investigação forense em várias fases, feita na unidade curricular de **Ciber-segurança Forense** do mestrado do Instituto Superior Técnico, em 2026/2027. Projeto de grupo.

O caso é **fictício** e foi criado pelos docentes, que o mudam todos os anos. Partia de uma página de *phishing* e de um conjunto de ficheiros escondidos, e o objetivo era reconstruir o que aconteceu a partir de provas digitais: imagens de memória e de disco, capturas de rede e ficheiros multimédia.

> **Este repositório não contém as provas do caso.** As imagens de memória e de disco, as capturas de rede, os ficheiros do cenário e os relatórios ficaram de fora, tal como credenciais e chaves recuperadas. Ficam só os scripts e as notas de metodologia. Os scripts precisam das provas originais para correr.

## 1. Esteganografia e recuperação de ficheiros

[`1-esteganografia-e-recuperacao/`](1-esteganografia-e-recuperacao)

| Script | Técnica |
|---|---|
| `extrair_lsb_video.py` | Extração de dados escondidos nos **bits menos significativos (LSB)** de píxeis fixos de cada frame de um vídeo, com um cabeçalho de tamanho no primeiro frame |
| `extract_iceberg_key.py` | Esteganografia no **domínio da frequência**: leitura dos **coeficientes DCT** de um JPEG (ordem *zig-zag*) para recuperar uma chave escondida |
| `extrai.py` + `gerar_tempos.sh` | Dados codificados nos **tempos entre frames** de um WebP animado (diferenças módulo 256) |
| `excel_recovery_*.py` | Reconstrução de uma imagem escondida nos valores numéricos de uma folha de cálculo (espaço de cor CIELAB → RGB), com deteção de padrões repetidos |
| `blank_recovery.sh` | Recuperação de um PNG com os *magic bytes* apagados (análise do cabeçalho com `hexdump` e correção com `dd`) |
| `generate_worldlists.py` | Geração de dicionários para ataque a *passwords* a partir de legendas recuperadas |

## 2. Forense de memória e de disco

[`2-memoria-e-disco/`](2-memoria-e-disco)

- **Memória RAM de um portátil Windows com Volatility 3** ([`comandos.log`](2-memoria-e-disco/comandos.log)): `pslist`/`pstree`/`psscan`, linhas de comando, rede (`netscan`), *hives* do registo (nome da máquina, fuso horário, *wallpaper*), `hashdump` e `lsadump`, e extração das **chaves BitLocker (FVEK)** da memória.
- **Disco encriptado com BitLocker**, aberto com **Dislocker** a partir das chaves extraídas. A seguir, extração de artefactos: *hives* SAM/SYSTEM/SECURITY, `NTUSER.DAT`, histórico do browser (SQLite), dados do Discord e *logs* (`copy_and_unmount.sh`, `fix_and_extract.sh`, `parse_browsers_and_chat.sh`).
- **`recyclebin.py`**: *parser* dos metadados da Reciclagem do Windows 10/11 (registos `$I`), que dá o caminho original, o tamanho e a hora em que o ficheiro foi apagado.
- **`match_carved.py`**: compara ficheiros recuperados por *carving* com uma lista de **hashes SHA-256** conhecidos.
- **`pass.py`**: constrói uma *password* a partir de pistas encontradas nas provas.

## 3. Forense de rede

[`3-rede/`](3-rede)

- Análise de uma captura de várias semanas com **Wireshark/tshark**, incluindo **desencriptação de TLS com o ficheiro de *keylog*** e de TLS em portas não-padrão (`-d tcp.port==8080,tls`).
- Reconstrução, a partir do tráfego desencriptado, de um **email de *phishing*** (sessão STARTTLS), de **mensagens de chat** (Discord e Mattermost) e de **ficheiros transferidos** (HTTP/2), com verificação por SHA-256 contra ficheiros de fases anteriores.
- Mapeamento de endereços IP para postos de trabalho e linha temporal das atividades.
- [`metodologia.md`](3-rede/metodologia.md) tem as notas da análise e [`comandos.log`](3-rede/comandos.log) todos os comandos usados. [`reconstruir_conversa.py`](3-rede/reconstruir_conversa.py) reconstrói as conversas do Mattermost a partir das respostas JSON da API, juntando duplicados e ordenando por canal e hora.

## Ferramentas

Volatility 3 · Dislocker · The Sleuth Kit · Wireshark/tshark · SQLite · John the Ripper · Python (Pillow, NumPy, scikit-image, openpyxl, jpeglib) · `hexdump`/`dd`/`shasum`

## Metodologia

Cada prova foi registada com o seu **SHA-256** (cadeia de custódia). Todos os comandos ficaram registados com a hora em que foram executados, para a análise poder ser repetida. Os resultados de cada fase foram reunidos numa linha temporal e num relatório pericial.
