import json
import os
import sys
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def consultar_ronda(foco=""):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "itens_ronda": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "itens_ronda": []}

    itens_ronda = []
    for it in dados:
        if not isinstance(it, dict):
            continue
        area_n = _normalizar(it.get("area", ""))
        tema_n = _normalizar(it.get("tema", ""))
        id_n = _normalizar(it.get("id", ""))
        if "ronda" in area_n or "ronda" in tema_n or id_n.startswith("ronda"):
            itens_ronda.append(it)

    foco_n = _normalizar(foco)
    if foco_n:
        palavras = [p for p in foco_n.split() if len(p) >= 2]
        filtrados = []
        for it in itens_ronda:
            blob = _normalizar(
                f"{it.get('tema', '')} {it.get('resumo_escritura', '')} "
                f"{it.get('valor_principio', '')} {it.get('ultimos_dias', '')}"
            )
            if any(p in blob for p in palavras):
                filtrados.append(it)
        if filtrados:
            itens_ronda = filtrados

    linhas = [
        "BLOCO SEPARADO: RONDA (MAIA)",
        "=" * 38,
    ]
    if foco:
        linhas.append(f"Foco da ronda: {foco}")
        linhas.append("")

    for idx, it in enumerate(itens_ronda, 1):
        linhas.append(f"{idx}) {it.get('tema', 'Ronda')} [{it.get('referencia', '')}]")
        if it.get("resumo_escritura"):
            linhas.append(f"   Resumo: {it['resumo_escritura']}")
        if it.get("valor_principio"):
            linhas.append(f"   Princípio: {it['valor_principio']}")
        if it.get("ultimos_dias"):
            linhas.append(f"   Últimos dias: {it['ultimos_dias']}")
        linhas.append("")

    return {
        "status": "ronda_consultada",
        "total_itens_ronda": len(itens_ronda),
        "texto": "\n".join(linhas).strip(),
        "itens_ronda": itens_ronda,
    }


def main():
    foco = " ".join(sys.argv[1:]).strip()
    res = consultar_ronda(foco)
    print(res.get("texto", json.dumps(res, ensure_ascii=False, indent=2)))


if __name__ == "__main__":
    main()
