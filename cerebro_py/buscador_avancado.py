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


def buscar_avancado(consulta, area="", limite=5):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "resultados": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "resultados": []}

    c_norm = _normalizar(consulta)
    a_norm = _normalizar(area)
    palavras = [p for p in c_norm.split(" ") if len(p) >= 2]
    achados = []

    for item in dados:
        if not isinstance(item, dict):
            continue
        if a_norm and a_norm not in _normalizar(item.get("area", "")):
            continue

        blob = _normalizar(
            f"{item.get('id', '')} {item.get('area', '')} {item.get('tema', '')} "
            f"{item.get('referencia', '')} {item.get('resumo_escritura', '')} "
            f"{item.get('valor_principio', '')} {item.get('ultimos_dias', '')}"
        )
        score = sum(1 for p in palavras if p in blob)
        if c_norm and c_norm in blob:
            score += 4
        if not c_norm:
            score = 1

        if score > 0:
            achados.append(
                {
                    "score": score,
                    "id": item.get("id", ""),
                    "area": item.get("area", ""),
                    "tema": item.get("tema", ""),
                    "referencia": item.get("referencia", ""),
                    "links": item.get("links", []),
                }
            )

    achados.sort(key=lambda x: x["score"], reverse=True)
    selecionados = achados[: max(1, int(limite))]
    return {
        "status": "ok",
        "consulta": consulta,
        "filtro_area": area,
        "total_encontrados": len(achados),
        "resultados": selecionados,
    }


def main():
    consulta = " ".join(sys.argv[1:]).strip()
    print(json.dumps(buscar_avancado(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
