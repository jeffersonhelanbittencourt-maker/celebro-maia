import json
import os
import subprocess

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PDF_ROOT = os.path.join(BASE_DIR, "dados", "manuais_pdf")
OUT_JSON = os.path.join(BASE_DIR, "dados", "importacoes", "pdfs_importados_auto.json")


def _extrair_texto_pdf(caminho_pdf):
    try:
        proc = subprocess.run(
            ["pdftotext", caminho_pdf, "-"],
            capture_output=True,
            text=True,
            timeout=25,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return " ".join(proc.stdout.split())[:1200]
    except Exception:
        pass
    return ""


def importar_pdfs():
    registros = []
    if not os.path.isdir(PDF_ROOT):
        return {"status": "pasta_pdf_nao_existe", "total": 0}

    for subpasta, area_padrao in [
        ("musicas", "Músicas e Hinos (PDF)"),
        ("revistas", "Revistas e Liahona (PDF)"),
        ("manuais", "Manuais e Guias (PDF)"),
    ]:
        pasta_alvo = os.path.join(PDF_ROOT, subpasta)
        if not os.path.isdir(pasta_alvo):
            continue
        for arq in sorted(os.listdir(pasta_alvo)):
            if not arq.lower().endswith(".pdf"):
                continue
            caminho = os.path.join(pasta_alvo, arq)
            trecho = _extrair_texto_pdf(caminho)
            resumo = (
                trecho
                if trecho
                else f"Arquivo PDF '{arq}' salvo em dados/manuais_pdf/{subpasta}/ pronto para consulta e leitura."
            )
            registros.append(
                {
                    "id": f"PDF-{subpasta.upper()}-{arq[:24]}",
                    "area": area_padrao,
                    "tema": f"{arq} ({subpasta})",
                    "referencia": f"Arquivo local: dados/manuais_pdf/{subpasta}/{arq}",
                    "resumo_escritura": resumo,
                    "valor_principio": f"Material em PDF organizado na categoria {area_padrao}.",
                    "ultimos_dias": "Estudo e consulta local offline no cérebro MAIA.",
                    "discursos": [],
                    "links": [],
                    "videos_pt": [],
                }
            )

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(registros, f, ensure_ascii=False, indent=2)

    return {"status": "pdfs_processados", "total": len(registros), "arquivo": OUT_JSON}


if __name__ == "__main__":
    print(json.dumps(importar_pdfs(), ensure_ascii=False, indent=2))
