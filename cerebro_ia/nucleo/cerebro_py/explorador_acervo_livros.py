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


def explorar(filtro=""):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "itens": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "itens": []}

    f_norm = _normalizar(filtro)
    encontrados = []
    por_area = {}

    for item in dados:
        if not isinstance(item, dict):
            continue
        area = item.get("area", "Sem Área")
        por_area[area] = por_area.get(area, 0) + 1

        blob = _normalizar(
            f"{item.get('id', '')} {area} {item.get('tema', '')} {item.get('referencia', '')}"
        )
        if not f_norm or f_norm in blob:
            encontrados.append(
                {
                    "id": item.get("id", ""),
                    "area": area,
                    "tema": item.get("tema", ""),
                    "referencia": item.get("referencia", ""),
                }
            )

    return {
        "status": "ok",
        "filtro": filtro,
        "contagem_por_area": por_area,
        "total_correspondentes": len(encontrados),
        "itens": encontrados,
    }


def main():
    filtro = " ".join(sys.argv[1:]).strip()
    print(json.dumps(explorar(filtro), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
