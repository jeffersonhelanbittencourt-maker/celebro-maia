import json
import os
import re
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from motor_pensamento_profundo import pensar_profundo  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
AUDIO_DIR = os.path.join(BASE_DIR, "dados", "audio_roteiros")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "roteiro").strip().lower())
    return limpo.strip("_")[:45] or "roteiro"


def exportar_roteiro(tema):
    os.makedirs(AUDIO_DIR, exist_ok=True)
    res = pensar_profundo(tema)
    caminho_txt = os.path.join(AUDIO_DIR, f"estudo_completo_{_slug(tema)}.txt")

    conteudo = (
        f"ROTEIRO DE ESTUDO - CEREBRO MAIA\n"
        f"Tema: {tema}\n"
        f"Registros conectados: {', '.join(res.get('registros_conectados') or [])}\n"
        f"========================================\n\n"
        f"{res.get('pensamento', '')}\n"
    )

    with open(caminho_txt, "w", encoding="utf-8") as f:
        f.write(conteudo)

    return {
        "status": "roteiro_completo_exportado",
        "arquivo_txt": caminho_txt,
        "caracteres": len(conteudo),
    }


def main():
    tema = " ".join(sys.argv[1:]).strip() or "familia liahona e paz nos ultimos dias"
    print(json.dumps(exportar_roteiro(tema), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
