import json
import os
import re
import sys
import textwrap

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from gerador_pdf_aula import PDF_OUT_DIR, _montar_pdf_bytes  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
AUDIO_DIR = os.path.join(BASE_DIR, "dados", "audio_roteiros")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "roteiro").strip().lower())
    return limpo.strip("_")[:45] or "roteiro"


def converter_roteiro_para_pdf(caminho_txt):
    if not caminho_txt or not os.path.isfile(caminho_txt):
        return {"status": "roteiro_nao_encontrado", "arquivo": caminho_txt}

    with open(caminho_txt, "r", encoding="utf-8") as f:
        texto = f.read()

    os.makedirs(PDF_OUT_DIR, exist_ok=True)
    base = os.path.splitext(os.path.basename(caminho_txt))[0]
    destino = os.path.join(PDF_OUT_DIR, f"{_slug(base)}.pdf")

    linhas = []
    for ln in texto.splitlines():
        if not ln.strip():
            linhas.append("")
        else:
            linhas.extend(textwrap.wrap(ln.strip(), width=86))

    pdf_bytes = _montar_pdf_bytes(linhas)
    with open(destino, "wb") as f:
        f.write(pdf_bytes)

    return {
        "status": "pdf_roteiro_gerado",
        "origem_txt": caminho_txt,
        "arquivo_pdf": destino,
        "tamanho_bytes": len(pdf_bytes),
    }


def main():
    if len(sys.argv) < 2:
        if os.path.isdir(AUDIO_DIR):
            txts = sorted(
                os.path.join(AUDIO_DIR, n)
                for n in os.listdir(AUDIO_DIR)
                if n.endswith(".txt")
            )
            if txts:
                print(json.dumps(converter_roteiro_para_pdf(txts[-1]), ensure_ascii=False, indent=2))
                return
        print("Uso: python cerebro_py/gerador_pdf_roteiro_e_notas.py <arquivo_roteiro.txt>")
        return
    print(json.dumps(converter_roteiro_para_pdf(sys.argv[1]), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
