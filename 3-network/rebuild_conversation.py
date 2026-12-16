#!/usr/bin/env python3
"""
Reconstrói conversas do Mattermost a partir de vários ficheiros JSON
(respostas da API guardadas em disco).

Uso:
    python rebuild_conversation.py                 # lê ./json, escreve ./saida
    python rebuild_conversation.py -i json -o saida
    python rebuild_conversation.py --tz UTC --incluir-apagadas

Como funciona:
  * Lê TODOS os ficheiros da pasta (mesmo sem extensão) e tenta fazer parse como JSON.
  * Percorre cada JSON recursivamente e apanha qualquer objeto que "pareça" um post
    (tem id, create_at, channel_id e message), seja qual for a estrutura que o contém
    ("posts", listas, "threads", etc.).
  * Junta tudo por id do post (duplicados entre ficheiros são fundidos; fica a versão
    com update_at mais recente).
  * Agrupa por channel_id e ordena por create_at.
  * Se encontrar objetos de utilizadores/canais nos ficheiros, usa os nomes em vez dos ids.

Saídas (na pasta de saída):
  * conversa_completa.txt   -> legível, todos os canais
  * conversa_completa.json  -> estruturado, para processar depois
"""

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9
    ZoneInfo = None


# ----------------------------------------------------------------------------
# Leitura e extração
# ----------------------------------------------------------------------------

def ler_json(caminho: Path):
    """Tenta ler um ficheiro como JSON (UTF-8, com ou sem BOM)."""
    try:
        with open(caminho, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"  [aviso] ignorado (não é JSON válido): {caminho.name[:60]} -> {e}",
              file=sys.stderr)
    except OSError as e:
        print(f"  [aviso] não consegui abrir {caminho.name[:60]}: {e}", file=sys.stderr)
    return None


def parece_post(d: dict) -> bool:
    return (
        isinstance(d.get("id"), str)
        and isinstance(d.get("create_at"), int)
        and "channel_id" in d
        and "message" in d
    )


def parece_utilizador(d: dict) -> bool:
    return isinstance(d.get("id"), str) and isinstance(d.get("username"), str)


def parece_canal(d: dict) -> bool:
    return (
        isinstance(d.get("id"), str)
        and "team_id" in d
        and ("display_name" in d or "name" in d)
        and "type" in d
        and "message" not in d
    )


def percorrer(obj, posts, utilizadores, canais):
    """Percorre o JSON recursivamente e recolhe posts, utilizadores e canais."""
    if isinstance(obj, dict):
        if parece_post(obj):
            posts.append(obj)
        elif parece_utilizador(obj):
            utilizadores[obj["id"]] = obj
        elif parece_canal(obj):
            canais[obj["id"]] = obj
        for v in obj.values():
            if isinstance(v, (dict, list)):
                percorrer(v, posts, utilizadores, canais)
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, (dict, list)):
                percorrer(item, posts, utilizadores, canais)


# ----------------------------------------------------------------------------
# Formatação
# ----------------------------------------------------------------------------

def nome_utilizador(uid, utilizadores):
    u = utilizadores.get(uid)
    if not u:
        return uid or "(desconhecido)"
    nome_completo = f"{u.get('first_name', '')} {u.get('last_name', '')}".strip()
    return nome_completo or u.get("nickname") or u["username"]


def nome_canal(cid, canais):
    c = canais.get(cid)
    if not c:
        return cid
    return c.get("display_name") or c.get("name") or cid


def formatar_data(ms, tz):
    return datetime.fromtimestamp(ms / 1000, tz=tz).strftime("%Y-%m-%d %H:%M:%S")


def ficheiros_do_post(p):
    meta = p.get("metadata") or {}
    return [
        {"nome": f.get("name"), "tamanho": f.get("size"), "tipo": f.get("mime_type")}
        for f in (meta.get("files") or [])
    ]


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-i", "--input", default="json", help="pasta com os JSON (default: json)")
    ap.add_argument("-o", "--output", default="saida", help="pasta de saída (default: saida)")
    ap.add_argument("--tz", default="Europe/Lisbon",
                    help="fuso horário para as datas (default: Europe/Lisbon)")
    ap.add_argument("--incluir-apagadas", action="store_true",
                    help="inclui mensagens com delete_at > 0")
    args = ap.parse_args()

    pasta = Path(args.input)
    if not pasta.is_dir():
        sys.exit(f"Pasta '{pasta}' não existe.")

    if args.tz.upper() == "UTC" or ZoneInfo is None:
        tz = timezone.utc
    else:
        try:
            tz = ZoneInfo(args.tz)
        except Exception:
            print(f"[aviso] fuso '{args.tz}' inválido, a usar UTC", file=sys.stderr)
            tz = timezone.utc

    # 1) Ler tudo
    todos_posts = []
    utilizadores, canais = {}, {}
    ficheiros = sorted(p for p in pasta.rglob("*") if p.is_file())
    lidos = 0
    for f in ficheiros:
        dados = ler_json(f)
        if dados is None:
            continue
        lidos += 1
        percorrer(dados, todos_posts, utilizadores, canais)

    # 2) Deduplicar por id (fica o update_at mais recente)
    por_id = {}
    for p in todos_posts:
        atual = por_id.get(p["id"])
        if atual is None or p.get("update_at", 0) >= atual.get("update_at", 0):
            por_id[p["id"]] = p

    posts = list(por_id.values())
    if not args.incluir_apagadas:
        posts = [p for p in posts if not p.get("delete_at")]

    # 3) Agrupar por canal e ordenar por timestamp (id como desempate estável)
    por_canal = defaultdict(list)
    for p in posts:
        por_canal[p["channel_id"]].append(p)
    for lst in por_canal.values():
        lst.sort(key=lambda p: (p["create_at"], p["id"]))

    # 4) Escrever resultados
    saida = Path(args.output)
    saida.mkdir(parents=True, exist_ok=True)

    linhas = []
    json_out = []
    # canais ordenados pela data da primeira mensagem
    for cid in sorted(por_canal, key=lambda c: por_canal[c][0]["create_at"]):
        msgs = por_canal[cid]
        titulo = nome_canal(cid, canais)
        linhas.append("=" * 80)
        linhas.append(f"CANAL: {titulo}   ({len(msgs)} mensagens)")
        linhas.append(f"id: {cid}")
        linhas.append("=" * 80)

        canal_json = {"channel_id": cid, "channel_name": titulo, "messages": []}

        for p in msgs:
            autor = nome_utilizador(p.get("user_id"), utilizadores)
            quando = formatar_data(p["create_at"], tz)
            prefixo = ""
            if p.get("root_id"):
                raiz = por_id.get(p["root_id"])
                if raiz:
                    resumo = (raiz.get("message") or "").replace("\n", " ")[:40]
                    prefixo = f"  ↳ (resposta a: \"{resumo}…\")"
                else:
                    prefixo = f"  ↳ (resposta a post {p['root_id']} — não encontrado nos ficheiros)"

            cabecalho = f"[{quando}] {autor}"
            if p.get("edit_at"):
                cabecalho += "  (editada)"
            if p.get("delete_at"):
                cabecalho += "  (APAGADA)"
            linhas.append(cabecalho)
            if prefixo:
                linhas.append(prefixo)
            for linha in (p.get("message") or "").splitlines() or [""]:
                linhas.append(f"    {linha}")
            for fx in ficheiros_do_post(p):
                linhas.append(f"    📎 {fx['nome']} ({fx['tamanho']} bytes, {fx['tipo']})")
            linhas.append("")

            canal_json["messages"].append({
                "id": p["id"],
                "datetime": formatar_data(p["create_at"], tz),
                "create_at": p["create_at"],
                "user_id": p.get("user_id"),
                "user": autor,
                "root_id": p.get("root_id") or None,
                "message": p.get("message"),
                "files": ficheiros_do_post(p),
                "edited": bool(p.get("edit_at")),
                "deleted": bool(p.get("delete_at")),
            })
        json_out.append(canal_json)
        linhas.append("")

    (saida / "conversa_completa.txt").write_text("\n".join(linhas), encoding="utf-8")
    (saida / "conversa_completa.json").write_text(
        json.dumps(json_out, ensure_ascii=False, indent=2), encoding="utf-8")

    # 5) Resumo
    print(f"Ficheiros encontrados : {len(ficheiros)} (JSON válidos: {lidos})")
    print(f"Posts lidos (c/ dups) : {len(todos_posts)}")
    print(f"Posts únicos          : {len(posts)}")
    print(f"Canais                : {len(por_canal)}")
    print(f"Escrito em            : {saida.resolve()}")


if __name__ == "__main__":
    main()
