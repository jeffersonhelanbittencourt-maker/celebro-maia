import json
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def organizar_por_area():
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "areas": {}}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "areas": {}}

    grupos = {}
    for item in dados:
        if not isinstance(item, dict):
            continue
        area = str(item.get("area") or "Sem Área")
        grupos.setdefault(area, []).append(
            {
                "id": item.get("id", ""),
                "tema": item.get("tema", ""),
                "referencia": item.get("referencia", ""),
            }
        )

    resumo = {
        area: {
            "quantidade": len(lista),
            "itens": lista,
        }
        for area, lista in sorted(grupos.items(), key=lambda x: x[0].lower())
    }

    return {
        "status": "organizado_com_sucesso",
        "total_registros": len(dados),
        "total_areas": len(resumo),
        "areas": resumo,
    }


def main():
    print(json.dumps(organizar_por_area(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
