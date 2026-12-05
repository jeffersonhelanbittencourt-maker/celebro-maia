import json
import os
import shutil

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def limpar_caches():
    removidos = []
    for raiz, dirs, files in os.walk(BASE_DIR):
        if ".git" in raiz.split(os.sep):
            continue
        for nome_dir in list(dirs):
            if nome_dir == "__pycache__":
                alvo = os.path.join(raiz, nome_dir)
                shutil.rmtree(alvo, ignore_errors=True)
                removidos.append(os.path.relpath(alvo, BASE_DIR))
                dirs.remove(nome_dir)
        for nome_arq in files:
            if nome_arq.endswith((".pyc", ".pyo")):
                alvo = os.path.join(raiz, nome_arq)
                try:
                    os.remove(alvo)
                    removidos.append(os.path.relpath(alvo, BASE_DIR))
                except OSError:
                    pass

    return {
        "status": "limpeza_concluida",
        "itens_removidos": len(removidos),
        "detalhes": removidos,
    }


if __name__ == "__main__":
    print(json.dumps(limpar_caches(), ensure_ascii=False, indent=2))
