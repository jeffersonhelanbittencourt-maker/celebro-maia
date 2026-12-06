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
    return limpo.strip("_")[:45] or "dossie"


def gerar_pdf_dossie(termo, max_itens=8):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "arquivo_pdf": ""}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "arquivo_pdf": ""}

    termo_norm = _normalizar(termo)
    selecionados = []
    for item in dados:
        if not isinstance(item, dict):
            continue
        blob = _normalizar(
            f"{item.get('id', '')} {item.get('area', '')} {item.get('tema', '')} "
            f"{item.get('referencia', '')} {item.get('resumo_escritura', '')} "
            f"{item.get('valor_principio', '')} {item.get('ultimos_dias', '')}"
        )
        if not termo_norm or termo_norm in blob:
            selecionados.append(item)

    selecionados = selecionados[: max(1, int(max_itens))]
    os.makedirs(PDF_OUT_DIR, exist_ok=True)

    linhas = [
        "MAIA - DOSSIE TEMATICO EM PDF",
        f"Tema / Filtro: {termo}",
        f"Registros incluidos: {len(selecionados)}",
        "=" * 72,
    ]

    for item in selecionados:
        linhas.append("")
        linhas.extend(textwrap.wrap(f"[{item.get('id', '')}] {item.get('tema', '')}", width=86))
        linhas.extend(textwrap.wrap(f"Referencia: {item.get('referencia', '')}", width=86))
        if item.get("resumo_escritura"):
            linhas.extend(textwrap.wrap(f"Escritura: {item.get('resumo_escritura')}", width=86))
        if item.get("valor_principio"):
            linhas.extend(textwrap.wrap(f"Principio: {item.get('valor_principio')}", width=86))
        if item.get("ultimos_dias"):
            linhas.extend(textwrap.wrap(f"Ultimos Dias: {item.get('ultimos_dias')}", width=86))
        linhas.append("-" * 72)

    caminho_pdf = os.path.join(PDF_OUT_DIR, f"dossie_{_slug(termo)}.pdf")
    pdf_bytes = _montar_pdf_bytes(linhas)
    with open(caminho_pdf, "wb") as f:
        f.write(pdf_bytes)

    return {
        "status": "pdf_dossie_gerado",
        "arquivo_pdf": caminho_pdf,
        "registros_incluidos": len(selecionados),
        "tamanho_bytes": len(pdf_bytes),
    }


def main():
    termo = " ".join(sys.argv[1:]).strip() or "ultimos dias"
    print(json.dumps(gerar_pdf_dossie(termo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
