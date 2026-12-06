import json
import os
import unicodedata
from memoria_sessao import carregar_sessao

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
JSON_P = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def sugerir_proximos(limite=5):
    base = []
    if os.path.isfile(JSON_P):
        try:
            with open(JSON_P, "r", encoding="utf-8") as f:
                dados = json.load(f)
            if isinstance(dados, list):
                base = [x for x in dados if isinstance(x, dict)]
        except Exception:
            base = []

    sessao = carregar_sessao()
    ultimo = norm(sessao.get("ultimo_tema", ""))

    temas_gerais = []
    temas_ronda = []
    for it in base:
        titulo = (it.get("tema") or "").strip()
        area = (it.get("area") or "").strip()
        if not titulo:
            continue
        if "ronda" in norm(area) or "ronda" in norm(titulo):
            if titulo not in temas_ronda:
                temas_ronda.append(titulo)
        else:
            if titulo not in temas_gerais:
                temas_gerais.append(titulo)

    if ultimo:
        palavras = [p for p in ultimo.split() if len(p) >= 3]
        if palavras:
            temas_gerais.sort(
                key=lambda t: sum(1 for p in palavras if p in norm(t)),
                reverse=True,
            )

    linhas = [
        "SUGESTÕES DE ESTUDO — MAIA",
        "=" * 34,
        f"Último foco da sessão: {sessao.get('ultimo_tema') or 'nenhum ainda'}",
        "\nTemas recomendados para continuar:",
    ]
    for t in temas_gerais[:limite]:
        linhas.append(f"• {t}")

    if temas_ronda:
        linhas.append("\nBloco Ronda (separado):")
        for r in temas_ronda[:3]:
            linhas.append(f"• {r}")

    return "\n".join(linhas)


if __name__ == "__main__":
    print(sugerir_proximos())
