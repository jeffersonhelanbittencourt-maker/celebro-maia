import hashlib
import json
import os
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKUP_DIR = os.path.join(BASE_DIR, "dados", "backups")
IGNORAR_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", "node_modules"}


def _sha256_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def gerar_manifesto():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    arquivos = []

    for raiz, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORAR_DIRS]
        for nome in sorted(files):
            caminho_abs = os.path.join(raiz, nome)
            rel = os.path.relpath(caminho_abs, BASE_DIR).replace("\\", "/")
            if rel.startswith("dados/backups/manifesto_github_geral.json"):
                continue
            try:
                tamanho = os.path.getsize(caminho_abs)
                sha = _sha256_arquivo(caminho_abs)
            except Exception as exc:
                tamanho = -1
                sha = f"erro:{exc}"

            arquivos.append(
                {
                    "arquivo": rel,
                    "tamanho_bytes": tamanho,
                    "sha256": sha,
                }
            )

    manifesto = {
        "status": "manifesto_gerado",
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "repositorio_local": BASE_DIR,
        "total_arquivos": len(arquivos),
        "arquivos": arquivos,
    }

    destino = os.path.join(BACKUP_DIR, "manifesto_github_geral.json")
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(manifesto, f, ensure_ascii=False, indent=2)

    return {
        "status": "manifesto_gerado",
        "total_arquivos": len(arquivos),
        "arquivo_manifesto": destino,
    }


def main():
    print(json.dumps(gerar_manifesto(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
