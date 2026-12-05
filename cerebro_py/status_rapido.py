import glob
import json
import os
import sqlite3

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "cerebro.db")
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")
GO_BIN = os.path.join(BASE_DIR, "motor_go", "buscar_memoria")


def obter_status():
    arquivos_json = sorted(glob.glob(os.path.join(IMPORT_DIR, "*.json")))
    db_ok = os.path.isfile(DB_PATH)
    json_ok = os.path.isfile(BASE_JSON_PATH)
    go_ok = os.path.isfile(GO_BIN) and os.access(GO_BIN, os.X_OK)

    qtd_db = 0
    if db_ok:
        conn = sqlite3.connect(DB_PATH)
        qtd_db = conn.execute("SELECT COUNT(*) FROM memorias").fetchone()[0]
        conn.close()

    return {
        "tudo_operacional": db_ok and json_ok and qtd_db > 0,
        "arquivos_importacao": len(arquivos_json),
        "registros_sqlite": qtd_db,
        "base_cerebro_json": json_ok,
        "motor_go_binario": go_ok,
    }


if __name__ == "__main__":
    print(json.dumps(obter_status(), ensure_ascii=False, indent=2))
