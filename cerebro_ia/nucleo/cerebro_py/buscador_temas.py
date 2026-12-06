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


def carregar_registros():
    if not os.path.isfile(BASE_JSON_PATH):
        return []
    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)
    return dados if isinstance(dados, list) else []


def listar_temas(filtro=""):
    registros = carregar_registros()
    filtro_norm = _normalizar(filtro)
    resultados = []

    for item in registros:
        if not isinstance(item, dict):
            continue
        blob = _normalizar(
            f"{item.get('id', '')} {item.get('area', '')} {item.get('tema', '')} {item.get('referencia', '')}"
        )
        if filtro_norm and filtro_norm not in blob:
            continue
        resultados.append(
            {
                "id": item.get("id", ""),
                "area": item.get("area", ""),
                "tema": item.get("tema", ""),
                "referencia": item.get("referencia", ""),
                "origem": item.get("arquivo_origem", ""),
            }
        )

    return {
        "filtro": filtro,
        "total_encontrado": len(resultados),
        "temas": resultados,
    }


def main():
    filtro = " ".join(sys.argv[1:]).strip()
    print(json.dumps(listar_temas(filtro), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
