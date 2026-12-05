import json
import os
import sys
import textwrap

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from gerador_pdf_aula import PDF_OUT_DIR, _montar_pdf_bytes  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def gerar_pdf_catalogo():
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "arquivo_pdf": ""}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "arquivo_pdf": ""}

    os.makedirs(PDF_OUT_DIR, exist_ok=True)
    linhas = [
        "MAIA - CATALOGO GERAL DE MEMORIAS E ESTUDO",
        f"Total de registros catalogados: {len(dados)}",
        "=" * 72,
    ]

    for idx, item in enumerate(dados, start=1):
        if not isinstance(item, dict):
            continue
        cab = f"{idx:02d}. [{item.get('id', '')}] {item.get('tema', '')}"
        ref = f"    Referencia: {item.get('referencia', '')} | Area: {item.get('area', '')}"
        linhas.extend(textwrap.wrap(cab, width=86))
        linhas.extend(textwrap.wrap(ref, width=86))
        linhas.append("-" * 72)

    caminho_pdf = os.path.join(PDF_OUT_DIR, "catalogo_memorias_maia.pdf")
    pdf_bytes = _montar_pdf_bytes(linhas)
    with open(caminho_pdf, "wb") as f:
        f.write(pdf_bytes)

    return {
        "status": "pdf_catalogo_gerado",
        "arquivo_pdf": caminho_pdf,
        "total_registros": len(dados),
        "tamanho_bytes": len(pdf_bytes),
    }


if __name__ == "__main__":
    print(json.dumps(gerar_pdf_catalogo(), ensure_ascii=False, indent=2))
