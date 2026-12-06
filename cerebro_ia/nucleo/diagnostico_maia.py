from collections import Counter
import json
import os
import sqlite3

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
JSON_P = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")
DB_P = os.path.join(RAIZ, "cerebro_ia", "dados", "cerebro.db")


def resumir_acervo():
    base = []
    if os.path.isfile(JSON_P):
        try:
            with open(JSON_P, "r", encoding="utf-8") as f:
                dados = json.load(f)
            if isinstance(dados, list):
                base = [x for x in dados if isinstance(x, dict)]
        except Exception:
            base = []

    areas = Counter((x.get("area") or "Sem área").strip() for x in base)
    incompletos = sum(
        1 for x in base
        if not (x.get("tema") or "").strip() or not (x.get("valor_principio") or x.get("resumo_escritura") or "").strip()
    )

    total_db = None
    if os.path.isfile(DB_P):
        try:
            conn = sqlite3.connect(DB_P)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM memorias")
            total_db = cur.fetchone()[0]
            conn.close()
        except Exception:
            total_db = None

    linhas = [
        "DIAGNÓSTICO DO CÉREBRO MAIA",
        "=" * 34,
        f"• Total no JSON: {len(base)} registro(s)",
        f"• Total no SQLite (memorias): {total_db if total_db is not None else 'não verificado'}",
        f"• Registros incompletos: {incompletos}",
        "• Distribuição por área:",
    ]
    for area, qtd in areas.most_common():
        linhas.append(f"  - {area}: {qtd}")

    return "\n".join(linhas)


if __name__ == "__main__":
    print(resumir_acervo())
