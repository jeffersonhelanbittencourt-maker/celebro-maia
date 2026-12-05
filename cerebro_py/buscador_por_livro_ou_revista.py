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


def buscar_livro_ou_liahona(termo="", limite=8):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "resultados": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "resultados": []}

    t_norm = _normalizar(termo)
    achados = []

    for item in dados:
        if not isinstance(item, dict):
            continue
        area = str(item.get("area", ""))
        eh_acervo = any(
            k in _normalizar(area + " " + str(item.get("id", "")))
            for k in ["livro", "liahona", "mormon", "convenios", "perola", "testamento", "santos", "familia", "hinos", "topicos", "liv-", "liah-"]
        )
        if not eh_acervo and t_norm:
            continue

        blob = _normalizar(
            f"{item.get('id', '')} {area} {item.get('tema', '')} {item.get('referencia', '')} {item.get('resumo_escritura', '')}"
        )
        if not t_norm or t_norm in blob:
            achados.append(
                {
                    "id": item.get("id", ""),
                    "area": area,
                    "tema": item.get("tema", ""),
                    "referencia": item.get("referencia", ""),
                    "links": item.get("links", []),
                }
            )

    selecionados = achados[: max(1, int(limite))]
    return {
        "status": "ok",
        "termo": termo,
        "total_encontrados": len(achados),
        "resultados": selecionados,
    }


def main():
    termo = " ".join(sys.argv[1:]).strip()
    print(json.dumps(buscar_livro_ou_liahona(termo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
