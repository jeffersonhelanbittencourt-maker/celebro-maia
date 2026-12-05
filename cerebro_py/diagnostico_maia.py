import glob
import json
import os
import sqlite3

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "cerebro.db")
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")
GO_BIN_PATH = os.path.join(BASE_DIR, "motor_go", "buscar_memoria")
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")
ACERVO_DIR = os.path.join(BASE_DIR, "backend", "app", "acervo")


def gerar_diagnostico():
    arquivos_json = sorted(glob.glob(os.path.join(IMPORT_DIR, "*.json")))
    db_existe = os.path.exists(DB_PATH)
    base_json_existe = os.path.exists(BASE_JSON_PATH)
    go_bin_existe = os.path.isfile(GO_BIN_PATH) and os.access(GO_BIN_PATH, os.X_OK)

    total_db = 0
    if db_existe:
        conn = sqlite3.connect(DB_PATH)
        total_db = conn.execute("SELECT COUNT(*) FROM memorias").fetchone()[0]
        conn.close()

    total_base_json = 0
    if base_json_existe:
        with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
            dados = json.load(f)
            if isinstance(dados, list):
                total_base_json = len(dados)

    subpastas_acervo = {}
    if os.path.isdir(ACERVO_DIR):
        for nome in sorted(os.listdir(ACERVO_DIR)):
            caminho_indice = os.path.join(ACERVO_DIR, nome, "indice_itens.json")
            if os.path.isfile(caminho_indice):
                with open(caminho_indice, "r", encoding="utf-8") as f:
                    lst = json.load(f)
                    subpastas_acervo[nome] = len(lst) if isinstance(lst, list) else 0

    return {
        "projeto": "maia-cerebro-hibrido",
        "sqlite_ativo": db_existe,
        "registros_sqlite": total_db,
        "base_cerebro_json_ativo": base_json_existe,
        "registros_base_json": total_base_json,
        "motor_go_compilado": go_bin_existe,
        "arquivos_importacao": len(arquivos_json),
        "acervo_por_pasta": subpastas_acervo,
    }


if __name__ == "__main__":
    print(json.dumps(gerar_diagnostico(), ensure_ascii=False, indent=2))
