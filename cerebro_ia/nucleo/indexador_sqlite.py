import json
import os
import sqlite3
import unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CEREBRO_DIR = os.path.join(RAIZ, "cerebro_ia")
BASE_JSON = os.path.join(CEREBRO_DIR, "dados", "base_cerebro.json")
DB_PATH = os.path.join(CEREBRO_DIR, "dados", "cerebro.db")


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return " ".join(t.split())


def indexar_base():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    itens = []
    if os.path.isfile(BASE_JSON):
        try:
            with open(BASE_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                itens = [x for x in data if isinstance(x, dict)]
        except Exception:
            itens = []

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS conhecimento (
            id TEXT PRIMARY KEY,
            area TEXT,
            tema TEXT,
            referencia TEXT,
            resumo_escritura TEXT,
            valor_principio TEXT,
            ultimos_dias TEXT,
            texto_busca TEXT
        );
        """
    )
    cur.execute("CREATE INDEX IF NOT EXISTS idx_conhecimento_area ON conhecimento(area);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_conhecimento_tema ON conhecimento(tema);")

    inseridos = 0
    for idx, it in enumerate(itens, 1):
        item_id = str(it.get("id") or f"item_{idx}")
        area = str(it.get("area") or "Geral")
        tema = str(it.get("tema") or "Sem tema")
        ref = str(it.get("referencia") or "")
        resumo = str(it.get("resumo_escritura") or "")
        principio = str(it.get("valor_principio") or "")
        ultimos = str(it.get("ultimos_dias") or "")
        busca = norm(f"{item_id} {area} {tema} {ref} {resumo} {principio} {ultimos}")

        cur.execute(
            """
            INSERT OR REPLACE INTO conhecimento
            (id, area, tema, referencia, resumo_escritura, valor_principio, ultimos_dias, texto_busca)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (item_id, area, tema, ref, resumo, principio, ultimos, busca),
        )
        inseridos += 1

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM conhecimento;")
    total_db = cur.fetchone()[0]
    conn.close()

    return {
        "status": "indexado",
        "db_path": DB_PATH,
        "processados_json": inseridos,
        "total_na_tabela": total_db,
    }


def main():
    print(json.dumps(indexar_base(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
