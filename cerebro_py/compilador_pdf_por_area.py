import json
import os
import re
import sys
import textwrap
import unicodedata

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from gerador_pdf_aula import PDF_OUT_DIR, _montar_pdf_bytes  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", _normalizar(texto))
    return limpo.strip("_")[:45] or "area"


def compilar_area_pdf(area_alvo):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "arquivo_pdf": ""}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "arquivo_pdf": ""}

    alvo_norm = _normalizar(area_alvo)
    itens = [
        it
        for it in dados
        if isinstance(it, dict) and alvo_norm in _normalizar(it.get("area", ""))
    ]

    os.makedirs(PDF_OUT_DIR, exist_ok=True)
    linhas = [
        "MAIA - COMPILADO POR AREA DO ACERVO",
        f"Area solicitada: {area_alvo}",
        f"Itens encontrados: {len(itens)}",
        "=" * 72,
    ]

    for it in itens:
        linhas.append("")
        linhas.extend(textwrap.wrap(f"[{it.get('id', '')}] {it.get('tema', '')}", width=86))
        linhas.extend(textwrap.wrap(f"Referencia: {it.get('referencia', '')}", width=86))
        if it.get("valor_principio"):
            linhas.extend(textwrap.wrap(f"Principio: {it.get('valor_principio')}", width=86))
        if it.get("ultimos_dias"):
            linhas.extend(textwrap.wrap(f"Ultimos Dias: {it.get('ultimos_dias')}", width=86))
        linhas.append("-" * 72)

    destino = os.path.join(PDF_OUT_DIR, f"area_{_slug(area_alvo)}.pdf")
    pdf_bytes = _montar_pdf_bytes(linhas)
    with open(destino, "wb") as f:
        f.write(pdf_bytes)

    return {
        "status": "pdf_area_gerado",
        "area": area_alvo,
        "itens": len(itens),
        "arquivo_pdf": destino,
        "tamanho_bytes": len(pdf_bytes),
    }


def main():
    area = " ".join(sys.argv[1:]).strip() or "Liahona"
    print(json.dumps(compilar_area_pdf(area), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
