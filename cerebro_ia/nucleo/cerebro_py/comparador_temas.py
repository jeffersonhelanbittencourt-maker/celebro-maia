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


def _filtrar(dados, termo):
    termo_norm = _normalizar(termo)
    achados = []
    for item in dados:
        if not isinstance(item, dict):
            continue
        blob = _normalizar(
            f"{item.get('id', '')} {item.get('tema', '')} {item.get('referencia', '')} "
            f"{item.get('valor_principio', '')} {item.get('ultimos_dias', '')}"
        )
        if not termo_norm or termo_norm in blob:
            achados.append(
                {
                    "id": item.get("id", ""),
                    "tema": item.get("tema", ""),
                    "referencia": item.get("referencia", ""),
                }
            )
    return achados


def comparar(termo_a, termo_b):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada"}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido"}

    lista_a = _filtrar(dados, termo_a)
    lista_b = _filtrar(dados, termo_b)
    ids_a = {x["id"] for x in lista_a}
    ids_b = {x["id"] for x in lista_b}
    em_comum = sorted(ids_a.intersection(ids_b))

    return {
        "status": "ok",
        "termo_a": termo_a,
        "total_a": len(lista_a),
        "itens_a": lista_a,
        "termo_b": termo_b,
        "total_b": len(lista_b),
        "itens_b": lista_b,
        "ids_em_comum": em_comum,
    }


def main():
    if len(sys.argv) < 3:
        print('Uso: python cerebro_py/comparador_temas.py "termo1" "termo2"')
        return
    print(json.dumps(comparar(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
