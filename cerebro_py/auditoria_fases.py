import glob
import json
import os
import sqlite3
import subprocess
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "cerebro.db")
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")
EXPORT_DIR = os.path.join(BASE_DIR, "dados", "exportacoes")
AUDIO_DIR = os.path.join(BASE_DIR, "dados", "audio_roteiros")
ACERVO_DIR = os.path.join(BASE_DIR, "backend", "app", "acervo")
GO_BIN = os.path.join(BASE_DIR, "motor_go", "buscar_memoria")

ARQUIVOS_ESPERADOS = [
    "banco/importar_colecao.py",
    "banco/sincronizar_tudo.py",
    "motor_go/buscar_memoria.go",
    "cerebro_py/professor_hibrido.py",
    "cerebro_py/voz_e_midia.py",
    "cerebro_py/perguntar.py",
    "cerebro_py/acervo_organizador.py",
    "cerebro_py/compositor_aula.py",
    "cerebro_py/validador_memoria.py",
    "cerebro_py/cli_maia.py",
    "cerebro_py/diagnostico_maia.py",
    "cerebro_py/buscador_temas.py",
    "cerebro_py/exportador_estudo.py",
]


def auditar():
    arquivos_faltando = [
        rel for rel in ARQUIVOS_ESPERADOS if not os.path.isfile(os.path.join(BASE_DIR, rel))
    ]

    jsons_importacao = sorted(
        os.path.basename(p) for p in glob.glob(os.path.join(IMPORT_DIR, "*.json"))
    )

    total_json_itens = 0
    ids_json = []
    for nome in jsons_importacao:
        caminho = os.path.join(IMPORT_DIR, nome)
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)
            if isinstance(dados, list):
                total_json_itens += len(dados)
                for item in dados:
                    if isinstance(item, dict) and item.get("id"):
                        ids_json.append(item["id"])

    total_sqlite = 0
    if os.path.isfile(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        total_sqlite = conn.execute("SELECT COUNT(*) FROM memorias").fetchone()[0]
        conn.close()

    total_base_json = 0
    if os.path.isfile(BASE_JSON_PATH):
        with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
            base_dados = json.load(f)
            if isinstance(base_dados, list):
                total_base_json = len(base_dados)

    acervo_contagem = {}
    if os.path.isdir(ACERVO_DIR):
        for pasta in sorted(os.listdir(ACERVO_DIR)):
            idx_path = os.path.join(ACERVO_DIR, pasta, "indice_itens.json")
            if os.path.isfile(idx_path):
                with open(idx_path, "r", encoding="utf-8") as f:
                    lst = json.load(f)
                    acervo_contagem[pasta] = len(lst) if isinstance(lst, list) else 0

    go_ok = os.path.isfile(GO_BIN) and os.access(GO_BIN, os.X_OK)

    teste_cli = subprocess.run(
        [sys.executable, os.path.join(BASE_DIR, "cerebro_py", "cli_maia.py"), "aula", "vigilancia espiritual"],
        capture_output=True,
        text=True,
        check=False,
    )
    aula_respondeu_ok = (
        teste_cli.returncode == 0
        and len((teste_cli.stdout or "").strip()) > 80
    )

    relatorio = {
        "fase_pronta_para_continuar": (
            len(arquivos_faltando) == 0
            and total_json_itens > 0
            and total_json_itens == total_sqlite
            and total_json_itens == total_base_json
            and len(ids_json) == len(set(ids_json))
            and aula_respondeu_ok
        ),
        "arquivos_faltando": arquivos_faltando,
        "arquivos_importacao": jsons_importacao,
        "quantidade_arquivos_importacao": len(jsons_importacao),
        "total_registros_json": total_json_itens,
        "ids_unicos": len(set(ids_json)),
        "total_registros_sqlite": total_sqlite,
        "total_registros_base_json": total_base_json,
        "binario_go_pronto": go_ok,
        "acervo_por_pasta": acervo_contagem,
        "aula_respondeu_ok": aula_respondeu_ok,
        "pastas_apoio": {
            "exportacoes_existe": os.path.isdir(EXPORT_DIR),
            "audio_roteiros_existe": os.path.isdir(AUDIO_DIR),
        },
    }
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    auditar()
