import json
import os
import sqlite3
import subprocess
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "cerebro.db")
MEMORIA_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")
GO_BIN_PATH = os.path.join(BASE_DIR, "motor_go", "buscar_memoria")


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def _carregar_memorias():
    if os.path.exists(MEMORIA_JSON_PATH):
        with open(MEMORIA_JSON_PATH, "r", encoding="utf-8") as f:
            dados = json.load(f)
            if isinstance(dados, list) and dados:
                return dados

    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        linhas = conn.execute(
            """
            SELECT id, area, tema, referencia, resumo_escritura,
                   valor_principio, ultimos_dias, discursos_json,
                   assuntos, links_json, videos_pt_json, arquivo_origem
            FROM memorias
            ORDER BY id ASC
            """
        ).fetchall()
        conn.close()
        return [
            {
                "id": r[0],
                "area": r[1],
                "tema": r[2],
                "referencia": r[3],
                "resumo_escritura": r[4],
                "valor_principio": r[5],
                "ultimos_dias": r[6],
                "discursos": json.loads(r[7] or "[]"),
                "assuntos": r[8],
                "links": json.loads(r[9] or "[]"),
                "videos_pt": json.loads(r[10] or "[]"),
                "arquivo_origem": r[11],
            }
            for r in linhas
        ]
    return []


def _buscar_via_go(consulta):
    if not os.path.isfile(GO_BIN_PATH) or not os.access(GO_BIN_PATH, os.X_OK):
        return None
    try:
        proc = subprocess.run(
            [GO_BIN_PATH, consulta],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            itens = json.loads(proc.stdout)
            if isinstance(itens, list):
                return itens
    except Exception:
        return None
    return None


def _buscar_via_python(consulta, itens):
    consulta_norm = _normalizar(consulta)
    termos = [t for t in consulta_norm.split() if len(t) >= 2]
    ranqueados = []

    for item in itens:
        tema_norm = _normalizar(item.get("tema", ""))
        assuntos_norm = _normalizar(item.get("assuntos", ""))
        ref_norm = _normalizar(item.get("referencia", ""))
        escritura_norm = _normalizar(item.get("resumo_escritura", ""))
        valor_norm = _normalizar(item.get("valor_principio", ""))
        ultimos_norm = _normalizar(item.get("ultimos_dias", ""))

        score = 0
        if consulta_norm and consulta_norm in tema_norm:
            score += 20
        for t in termos:
            if t in tema_norm:
                score += 8
            if t in assuntos_norm:
                score += 6
            if t in ref_norm:
                score += 5
            if t in ultimos_norm:
                score += 4
            if t in valor_norm:
                score += 3
            if t in escritura_norm:
                score += 2

        if score > 0:
            copia = dict(item)
            copia["score"] = score
            ranqueados.append(copia)

    ranqueados.sort(key=lambda x: (-x.get("score", 0), x.get("id", "")))
    return ranqueados[:5]


def buscar_memorias(consulta):
    resultados_go = _buscar_via_go(consulta)
    if resultados_go is not None and len(resultados_go) > 0:
        return resultados_go, "go"

    itens = _carregar_memorias()
    return _buscar_via_python(consulta, itens), "python"


def dar_aula(consulta):
    matches, motor_usado = buscar_memorias(consulta)
    if not matches:
        return {
            "consulta": consulta,
            "motor": motor_usado,
            "encontrou": False,
            "aula_texto": (
                f"Ainda não encontrei um registro específico para '{consulta}' na memória atual. "
                "Importe mais partes em dados/importacoes/ ou amplie os termos da pergunta."
            ),
            "referencias": [],
            "discursos": [],
            "links": [],
            "videos_pt": [],
        }

    principal = matches[0]
    complementares = matches[1:3]

    partes_aula = [
        f"Tema em foco: {principal.get('tema', '')} ({principal.get('area', '')})",
        f"Escritura e referência: {principal.get('referencia', '')} — {principal.get('resumo_escritura', '')}",
        f"Valor e princípio prático: {principal.get('valor_principio', '')}",
        f"Contexto dos últimos dias: {principal.get('ultimos_dias', '')}",
    ]

    for comp in complementares:
        partes_aula.append(
            f"Conexão complementar ({comp.get('referencia', '')} — {comp.get('tema', '')}): "
            f"{comp.get('valor_principio', '')}"
        )

    referencias = [m.get("referencia", "") for m in matches if m.get("referencia")]
    discursos = []
    links = []
    videos_pt = []
    for m in matches:
        discursos.extend(m.get("discursos") or [])
        links.extend(m.get("links") or [])
        videos_pt.extend(m.get("videos_pt") or [])

    return {
        "consulta": consulta,
        "motor": motor_usado,
        "encontrou": True,
        "id_principal": principal.get("id"),
        "aula_texto": "\n\n".join(partes_aula),
        "referencias": list(dict.fromkeys(referencias)),
        "discursos": list(dict.fromkeys(discursos)),
        "links": list(dict.fromkeys(links)),
        "videos_pt": list(dict.fromkeys(videos_pt)),
        "total_correspondencias": len(matches),
    }
