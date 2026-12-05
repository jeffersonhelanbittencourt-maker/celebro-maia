import glob
import json
import os
import sqlite3

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "cerebro.db")
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")
EXPORT_DIR = os.path.join(BASE_DIR, "dados", "exportacoes")
AUDIO_DIR = os.path.join(BASE_DIR, "dados", "audio_roteiros")
ACERVO_DIR = os.path.join(BASE_DIR, "backend", "app", "acervo")


def gerar_resumo():
    arquivos_json = sorted(glob.glob(os.path.join(IMPORT_DIR, "*.json")))
    exportados = sorted(glob.glob(os.path.join(EXPORT_DIR, "*.md")))
    roteiros = sorted(glob.glob(os.path.join(AUDIO_DIR, "*.txt")))

    total_db = 0
    if os.path.isfile(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        total_db = conn.execute("SELECT COUNT(*) FROM memorias").fetchone()[0]
        conn.close()

    pastas_acervo = []
    if os.path.isdir(ACERVO_DIR):
        pastas_acervo = sorted(
            d for d in os.listdir(ACERVO_DIR) if os.path.isdir(os.path.join(ACERVO_DIR, d))
        )

    return {
        "arquivos_json_importacao": len(arquivos_json),
        "registros_no_banco": total_db,
        "subpastas_acervo": pastas_acervo,
        "aulas_exportadas_md": len(exportados),
        "roteiros_audio_gerados": len(roteiros),
    }


if __name__ == "__main__":
    print(json.dumps(gerar_resumo(), ensure_ascii=False, indent=2))
