import glob
import json
import os
import sqlite3

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "cerebro.db")
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")
GO_BIN = os.path.join(BASE_DIR, "motor_go", "buscar_memoria")


def verificar_integridade():
    arquivos_json = sorted(glob.glob(os.path.join(IMPORT_DIR, "*.json")))
    erros_json = []
    total_importacao = 0

    for arq in arquivos_json:
        try:
            with open(arq, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    total_importacao += len(data)
                else:
                    erros_json.append(f"{os.path.basename(arq)}: não é lista")
        except Exception as exc:
            erros_json.append(f"{os.path.basename(arq)}: {exc}")

    total_sqlite = None
    erro_sqlite = None
    if os.path.isfile(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            total_sqlite = conn.execute("SELECT COUNT(*) FROM memorias").fetchone()[0]
            conn.close()
        except Exception as exc:
            erro_sqlite = str(exc)
    else:
        erro_sqlite = "cerebro.db inexistente"

    total_base = None
    erro_base = None
    if os.path.isfile(BASE_JSON_PATH):
        try:
            with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
                base_data = json.load(f)
                total_base = len(base_data) if isinstance(base_data, list) else -1
        except Exception as exc:
            erro_base = str(exc)
    else:
        erro_base = "base_cerebro.json inexistente"

    go_ok = os.path.isfile(GO_BIN) and os.access(GO_BIN, os.X_OK)

    integridade_ok = (
        len(erros_json) == 0
        and erro_sqlite is None
        and erro_base is None
        and total_importacao == total_sqlite == total_base
    )

    return {
        "integridade_ok": integridade_ok,
        "arquivos_json_lidos": len(arquivos_json),
        "erros_json": erros_json,
        "total_importacao": total_importacao,
        "total_sqlite": total_sqlite,
        "erro_sqlite": erro_sqlite,
        "total_base_json": total_base,
        "erro_base_json": erro_base,
        "binario_go_pronto": go_ok,
    }


if __name__ == "__main__":
    print(json.dumps(verificar_integridade(), ensure_ascii=False, indent=2))
