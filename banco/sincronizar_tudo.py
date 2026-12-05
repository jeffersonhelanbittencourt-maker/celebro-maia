import glob
import json
import os
import shutil
import sqlite3
import subprocess
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BANCO_DIR = os.path.join(BASE_DIR, "banco")
MOTOR_GO_DIR = os.path.join(BASE_DIR, "motor_go")
GO_SRC = os.path.join(MOTOR_GO_DIR, "buscar_memoria.go")
GO_BIN = os.path.join(MOTOR_GO_DIR, "buscar_memoria")
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")
DB_PATH = os.path.join(BASE_DIR, "cerebro.db")
MEMORIA_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def compilar_go_se_precisar():
    if not os.path.isfile(GO_SRC):
        return {"go_status": "fonte_nao_encontrada"}
    if shutil.which("go") is None:
        return {"go_status": "go_nao_instalado"}

    precisa_compilar = not os.path.isfile(GO_BIN)
    if not precisa_compilar:
        precisa_compilar = os.path.getmtime(GO_SRC) > os.path.getmtime(GO_BIN)

    if not precisa_compilar:
        return {"go_status": "binario_atualizado", "binario": GO_BIN}

    proc = subprocess.run(
        ["go", "build", "-o", GO_BIN, GO_SRC],
        cwd=MOTOR_GO_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode == 0:
        return {"go_status": "compilado_com_sucesso", "binario": GO_BIN}
    return {"go_status": "erro_compilacao", "detalhe": proc.stderr.strip()}


def executar_importacao():
    importador_py = os.path.join(BANCO_DIR, "importar_colecao.py")
    if os.path.isfile(importador_py):
        proc = subprocess.run(
            [sys.executable, importador_py],
            capture_output=True,
            text=True,
            check=False,
        )
        return {
            "importacao_ok": proc.returncode == 0,
            "saida": proc.stdout.strip() or proc.stderr.strip(),
        }
    return {"importacao_ok": False, "saida": "importar_colecao.py ausente"}


def resumir_cerebro():
    arquivos_json = sorted(glob.glob(os.path.join(IMPORT_DIR, "*.json")))
    total_db = 0
    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.execute("SELECT COUNT(*) FROM memorias")
        total_db = cur.fetchone()[0]
        conn.close()

    total_json = 0
    if os.path.exists(MEMORIA_JSON_PATH):
        with open(MEMORIA_JSON_PATH, "r", encoding="utf-8") as f:
            dados = json.load(f)
            if isinstance(dados, list):
                total_json = len(dados)

    return {
        "arquivos_importacao_encontrados": [os.path.basename(p) for p in arquivos_json],
        "quantidade_arquivos_json": len(arquivos_json),
        "registros_sqlite": total_db,
        "registros_base_json": total_json,
    }


def main():
    go_info = compilar_go_se_precisar()
    imp_info = executar_importacao()
    resumo = resumir_cerebro()

    relatorio = {
        "motor_go": go_info,
        "importacao": imp_info,
        "resumo": resumo,
    }
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
