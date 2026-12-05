import glob
import json
import os
import sqlite3

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")
DB_PATH = os.path.join(BASE_DIR, "cerebro.db")
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def criar_tabela(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS memorias (
            id TEXT PRIMARY KEY,
            area TEXT,
            tema TEXT,
            referencia TEXT,
            resumo_escritura TEXT,
            valor_principio TEXT,
            ultimos_dias TEXT,
            discursos_json TEXT,
            links_json TEXT,
            videos_pt_json TEXT,
            arquivo_origem TEXT
        )
        """
    )


def importar_tudo():
    os.makedirs(IMPORT_DIR, exist_ok=True)
    arquivos = sorted(glob.glob(os.path.join(IMPORT_DIR, "*.json")))

    conn = sqlite3.connect(DB_PATH)
    criar_tabela(conn)

    consolidado = []
    ids_processados = set()

    for caminho in arquivos:
        nome_arquivo = os.path.basename(caminho)
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)
        except Exception as exc:
            print(f"[AVISO] Falha ao ler {nome_arquivo}: {exc}")
            continue

        if not isinstance(dados, list):
            continue

        for item in dados:
            if not isinstance(item, dict):
                continue
            item_id = str(item.get("id", "")).strip()
            if not item_id or item_id in ids_processados:
                continue
            ids_processados.add(item_id)

            registro = {
                "id": item_id,
                "area": str(item.get("area", "")).strip(),
                "tema": str(item.get("tema", "")).strip(),
                "referencia": str(item.get("referencia", "")).strip(),
                "resumo_escritura": str(item.get("resumo_escritura", "")).strip(),
                "valor_principio": str(item.get("valor_principio", "")).strip(),
                "ultimos_dias": str(item.get("ultimos_dias", "")).strip(),
                "discursos": item.get("discursos") if isinstance(item.get("discursos"), list) else [],
                "links": item.get("links") if isinstance(item.get("links"), list) else [],
                "videos_pt": item.get("videos_pt") if isinstance(item.get("videos_pt"), list) else [],
                "arquivo_origem": nome_arquivo,
            }

            conn.execute(
                """
                INSERT OR REPLACE INTO memorias (
                    id, area, tema, referencia, resumo_escritura,
                    valor_principio, ultimos_dias, discursos_json,
                    links_json, videos_pt_json, arquivo_origem
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    registro["id"],
                    registro["area"],
                    registro["tema"],
                    registro["referencia"],
                    registro["resumo_escritura"],
                    registro["valor_principio"],
                    registro["ultimos_dias"],
                    json.dumps(registro["discursos"], ensure_ascii=False),
                    json.dumps(registro["links"], ensure_ascii=False),
                    json.dumps(registro["videos_pt"], ensure_ascii=False),
                    registro["arquivo_origem"],
                ),
            )
            consolidado.append(registro)

    conn.commit()
    conn.close()

    with open(BASE_JSON_PATH, "w", encoding="utf-8") as out:
        json.dump(consolidado, out, ensure_ascii=False, indent=2)

    print(
        json.dumps(
            {
                "status": "importacao_concluida",
                "arquivos_lidos": len(arquivos),
                "total_registros": len(consolidado),
                "banco_sqlite": DB_PATH,
                "base_json": BASE_JSON_PATH,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    importar_tudo()
