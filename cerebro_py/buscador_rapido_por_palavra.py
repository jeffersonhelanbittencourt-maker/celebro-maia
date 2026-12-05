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


def buscar_palavra(termo, limite=10):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "resultados": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "resultados": []}

    t_norm = _normalizar(termo)
    resultados = []

    for item in dados:
        if not isinstance(item, dict):
            continue
        texto_cheio = (
            f"{item.get('tema', '')} | {item.get('referencia', '')} | "
            f"{item.get('resumo_escritura', '')} | {item.get('valor_principio', '')} | "
            f"{item.get('ultimos_dias', '')}"
        )
        if not t_norm or t_norm in _normalizar(texto_cheio):
            resultados.append(
                {
                    "id": item.get("id", ""),
                    "area": item.get("area", ""),
                    "tema": item.get("tema", ""),
                    "referencia": item.get("referencia", ""),
                    "trecho": texto_cheio[:220],
                }
            )

    return {
        "status": "ok",
        "termo": termo,
        "total": len(resultados),
        "resultados": resultados[: max(1, int(limite))],
    }


def main():
    termo = " ".join(sys.argv[1:]).strip() or "paz"
    print(json.dumps(buscar_palavra(termo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
