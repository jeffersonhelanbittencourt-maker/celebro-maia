import json
import os
import re
import shutil
import subprocess
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PDF_MANUAIS = os.path.join(BASE_DIR, "dados", "manuais_pdf")
ENTRADA_BRUTA = os.path.join(BASE_DIR, "dados", "entrada_bruta")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "pdf").strip().lower())
    return limpo.strip("_")[:45] or "pdf"


def extrair_pdfs():
    if not shutil.which("pdftotext"):
        return {
            "status": "pdftotext_nao_encontrado",
            "dica": "Instale com: pkg install -y poppler",
        }

    os.makedirs(PDF_MANUAIS, exist_ok=True)
    os.makedirs(ENTRADA_BRUTA, exist_ok=True)

    pdfs = [
        os.path.join(PDF_MANUAIS, n)
        for n in sorted(os.listdir(PDF_MANUAIS))
        if n.lower().endswith(".pdf")
    ]
    convertidos = []

    for pdf_path in pdfs:
        base = os.path.splitext(os.path.basename(pdf_path))[0]
        saida_txt = os.path.join(ENTRADA_BRUTA, f"pdf_{_slug(base)}.txt")
        proc = subprocess.run(
            ["pdftotext", pdf_path, saida_txt],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and os.path.isfile(saida_txt):
            convertidos.append(
                {
                    "origem_pdf": pdf_path,
                    "saida_txt": saida_txt,
                    "tamanho_bytes": os.path.getsize(saida_txt),
                }
            )

    return {
        "status": "extracao_concluida",
        "total_pdfs_encontrados": len(pdfs),
        "convertidos": convertidos,
    }


def main():
    print(json.dumps(extrair_pdfs(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
