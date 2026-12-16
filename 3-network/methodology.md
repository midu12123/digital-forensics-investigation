# evidence_net — Análise da captura de rede t3 (Lab 3)

**Prova:** `t3.pcapng` (rede da AMA, 28 jul–25 ago 2026) + `t3-tls.keys`
**Ferramenta:** Wireshark/tshark 4.6.9 (macOS)
**Integridade:** SHA-256 em `hashes.txt` (bate com a Tabela 1 do enunciado).
**Nota técnica:** a desencriptação TLS no tshark exige `-o tls.keylog_file:<CAMINHO ABSOLUTO>`.
Todos os comandos em `comandos.log`; outputs em `outputs/`; artefactos em `artifacts/`.

## Mapa IP → pessoa (topologia, Figura 1)
10.10.14.10 armando_ws (Armando Sacos) · 10.10.14.15 tiago_ws (Tiago Sintaxe) ·
10.10.14.22 ines_ws (Inês Paralelo) · 10.10.14.30 ricardo_ws (Ricardo Vale) ·
10.10.14.40 rfisco_ws (Rui Fisco) · 10.10.14.45 vitor_ws (Vítor Algoritmo) ·
10.10.14.1 gateway/proxy · 10.10.20.10 ama_intranet · 10.10.20.25 ama_mail · 10.10.20.50 sigma_node_04

## Achados principais
1. **tiago_ws (10.10.14.15) = Tiago Sintaxe = "DuckyDonald".**
   - **Upload** de `DuckyDonald-voice-msg.ogg` (Opus, 273 KB) para o Discord storage em **2026-08-18 14:11:09 UTC** (PUT; X-Goog-Date 20260818T141108Z). Artefacto: `artifacts/DuckyDonald-voice-msg.ogg`.
   - Uso intenso de Discord (discord.com, cdn.discordapp.com, gateway.discord.gg), Google accounts, YouTube.
   - Acedeu ao site de phishing **fenix.dpss.inesc-id.pt** (SNI) de dentro da AMA.
   - Usa `mail.ama.gov.pt`.
2. **Email de phishing recebido na AMA.** 2026-08-22 (data 06:45:10, entrega SMTP 07:00:00 UTC),
   `From: si@tecnico.ulisboa.pt` (falsificado) → `To: tiago.estagiario@ama.gov.pt`, assunto "Password do IST",
   link `https://fenix.dpss.inesc-id.pt/index.html`. Desencriptado da sessão STARTTLS. Artefacto: `artifacts/phishing_email_tiago.txt`.
3. **Chat interno da AMA** (`chat.ama.gov.pt`, Mattermost) usado por ricardo_ws (.30), ines_ws (.22), armando_ws (.10) — (conteúdo a analisar: relevante para irregularidades AMÉLIA).

## Liga às perguntas
- Q2 (quem transferiu documentos): tiago_ws = Tiago = DuckyDonald, de dentro da AMA.
- Q3 (atividades na AMA): upload p/ Discord, email de phishing recebido, chat interno, acesso ao phishing.
- Q5 (percurso dos ficheiros): a voice-msg sai da AMA (Tiago) via Discord → chega ao João (Stage I/II).

## Artefactos
- `DuckyDonald-voice-msg.ogg` — mensagem de voz (upload original do Tiago)
- `phishing_email_tiago.txt` — email de phishing desencriptado

## Limitações / a fazer
- Conteúdo do chat.ama.gov.pt (mensagens Mattermost) por analisar.
- Correlação com t1/t2 (abril/maio) e com os assignments 1/2 (perguntas 5 e 6, em grupo).

## ATUALIZAÇÃO — conteúdo recuperado (Discord + webmail)
### Conversa Discord Johnny ↔ DuckyDonald (artifacts/discord_johnny_ducky.txt, 42 msgs)
Capturada ao vivo porque tiago_ws (10.10.14.15) tinha a sessão Discord web aberta na AMA.
Confirma **DuckyDonald = Tiago Sintaxe** e reconstrói todo o percurso dos ficheiros (Q5):
- Relação de ~2 anos; Johnny é o "shadow"/aprendiz do Ducky em "illegal stuff".
- **2026-08-18 14:24** Ducky: recebeu uma imagem Telegram em russo ("a warning"), precisa de passar os ficheiros a alguém.
- **2026-08-18 15:25-15:26** Ducky: envia scripts para esconder os ficheiros em media pessoal; marca **dead-drop de USB** na **Locky locker #3 do Metro Alameda, código 676767** (foto: https://locky.westeurope.cloudapp.azure.com/lockyimage/4000461.jpg); "no email, nothing online".
- **2026-08-25 14:35-14:37** Johnny: já levantou a USB; ficheiros = "api tokens, a RAG patch, some python training script, PDFs about AMÉLIA". Ducky: corre cada script no ficheiro certo, esconde em media pessoal, guarda, **apaga os soltos e corre o secure delete**.
### Webmail (mail.ama.gov.pt = Roundcube)
tiago_ws abriu o webmail; a inbox mostra o email de phishing "Password do IST" (05:45). O 'set_quota' era só JS do Roundcube (não AMÉLIA).
### Chat AMA (Mattermost) — resumo
Triângulo Inês(casada c/ Armando)↔Ricardo; Inês aponta **Armando Sacos** aos "government tenders"; ambos cientes da rusga PJ (24/08). Afirmam "never touched AMELIA".

## sigma04.ama.gov.pt:8080 (nota)
Tráfego TLS em porta não-padrão; desencriptável forçando `-d tcp.port==8080,tls`. Na t3 contém apenas
6x `GET /health` de rfisco_ws (10.10.14.40) — health checks ao nó. Sem chamadas à API do AMÉLIA na t3
(as avaliações do AMÉLIA, se existirem, estarão na t1/t2). ARP limpo → captura no gateway, sem MITM.
Os 8 ficheiros escondidos NÃO circulam na t3 (foram por USB dead-drop); único artefacto do caso na rede: DuckyDonald-voice-msg.ogg.

## Navegação por posto (t3) + repositório documental da AMA
- armando_ws (10.10.14.10): mail/chat AMA, Google, E fóruns de infidelidade (loveshack.org, survivinginfidelity.com) -> o marido (Armando) a vigiar o caso Ines/Ricardo.
- tiago_ws: Discord (DuckyDonald), phishing fenix, webmail. ines_ws/ricardo_ws: chat + intranet.ama.gov.pt.
- rfisco_ws: só health checks ao sigma04 (nó AMÉLIA). vitor_ws: sem tráfego visível.
- **intranet.ama.gov.pt /docs/ (Repositório Documental AMA)**: ricardo_ws abriu a LISTAGEM (não descarregou).
  Ficheiros listados: amelia.pdf, Technical_Assurance.pdf, amelia_tools_config.json, evaluation_cases.csv,
  evaluation_scope.txt, Manual_Integracao_iAP_GovPT_2026.pdf, Regulamento_Interno_AMA_2025.pdf, Tabelas_Retencao_IRS_2026.pdf.
  -> Q1: na t3 NÃO há download do conteúdo (só nomes/existência); não recuperáveis byte-a-byte DESTA captura.
  -> Q5: confirma a ORIGEM dos ficheiros escondidos (amelia.pdf=Secret2, Technical_Assurance=Secret3, amelia_tools_config~Secret6) no repositório interno da AMA.
  -> Q4: existem evaluation_cases.csv / evaluation_scope.txt (dados de avaliação do AMÉLIA) — conteúdo talvez na t1/t2.

## *** ACHADO-CHAVE (Q1): Secret 1 recuperável da t3 ***
tiago_ws (10.10.14.15) descarregou a imagem i.redd.it/7nk4q8m2rvjg1.png em 2026-08-20 10:18:27 UTC.
O PNG completo foi extraído da captura (artifacts/f1_reddit_BASE_screenshot_RECOVERED.png).
SHA-256 = 76df940819110fc996599a9df24d54c3c55eaab85055cf1306acc2c375ee396b
=> IDÊNTICO ao f1.png / Secret 1 do Lab 1 (screenshot r/portugal, concursos BASE).
=> Q1: dos 8 ficheiros escondidos, o Secret 1 é RECUPERÁVEL BYTE-A-BYTE desta captura de rede.
=> Q5: prova que o Tiago (DuckyDonald) obteve/viu o screenshot do Reddit a 2026-08-20, de dentro da AMA.
(Nota: Google searches não capturáveis em claro — dentro de TLS para a Google.)
)

## Q1 — verificação exaustiva (hash de TODOS os objetos)
Exportados 1502 objetos HTTP(S) da t3 (476 únicos por SHA-256) e comparados com os hashes conhecidos
dos 8 ficheiros escondidos (f1-f8) e dos ficheiros-fonte (Lab1/Lab2). ÚNICO match: f1.png / Secret 1
(screenshot Reddit BASE), recuperável byte-a-byte. Nenhum outro ficheiro do caso é recuperável da t3.
ICMP: apenas echo request/reply normais (sem túnel/exfiltração). Varredura da t3 concluída.

## ICMP (análise detalhada)
717 msgs ICMP type 3 code 0 (Net Unreachable), geradas pelos gateways 10.10.20.1 / 10.10.14.1.
Pacote original embutido: hosts internos da AMA (ama_mail 10.10.20.25, sigma04 10.10.20.50, ricardo_ws
10.10.14.30) a tentarem alcançar 151.101.x.49 (Fastly CDN) e a serem bloqueados -> egress filtering da
rede AMA a CDNs externos (telemetria Mattermost/Ubuntu/fwupd). Benigno; sem túnel/exfiltração.
