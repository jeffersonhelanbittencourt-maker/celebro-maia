import glob
import json
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXPORT_DIR = os.path.join(BASE_DIR, "dados", "exportacoes")
AUDIO_DIR = os.path.join(BASE_DIR, "dados", "audio_roteiros")


def listar_historico():
    mds = sorted(os.path.basename(p) for p in glob.glob(os.path.join(EXPORT_DIR, "*.md")))
    txts = sorted(os.path.basename(p) for p in glob.glob(os.path.join(AUDIO_DIR, "*.txt")))

    return {
        "exportacoes_md": {
            "pasta": EXPORT_DIR,
            "total": len(mds),
            "arquivos": mds,
        },
        "roteiros_audio_txt": {
            "pasta": AUDIO_DIR,
            "total": len(txts),
            "arquivos": txts,
        },
    }


if __name__ == "__main__":
    print(json.dumps(listar_historico(), ensure_ascii=False, indent=2))
