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


def filtrar_registros(termo=""):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "resultados": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "resultados": []}

    termo_norm = _normalizar(termo)
    resultados = []

    for item in dados:
        if not isinstance(item, dict):
            continue
        conteudo = _normalizar(
            f"{item.get('id', '')} {item.get('area', '')} {item.get('tema', '')} "
            f"{item.get('referencia', '')} {item.get('valor_principio', '')} {item.get('ultimos_dias', '')}"
        )
        if termo_norm and termo_norm not in conteudo:
            continue
        resultados.append(
            {
                "id": item.get("id", ""),
                "area": item.get("area", ""),
                "tema": item.get("tema", ""),
                "referencia": item.get("referencia", ""),
                "ultimos_dias": item.get("ultimos_dias", ""),
            }
        )

    return {
        "status": "ok",
        "termo": termo,
        "total": len(resultados),
        "resultados": resultados,
    }


def main():
    termo = " ".join(sys.argv[1:]).strip()
    print(json.dumps(filtrar_registros(termo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
