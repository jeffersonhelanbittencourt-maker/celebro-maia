import json
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def gerar_plano(dias=7):
    try:
        dias = max(1, int(dias))
    except Exception:
        dias = 7

    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "plano": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list) or not dados:
        return {"status": "sem_registros", "plano": []}

    plano = []
    for dia in range(1, dias + 1):
        item = dados[(dia - 1) % len(dados)]
        plano.append(
            {
                "dia": dia,
                "id": item.get("id", ""),
                "tema": item.get("tema", ""),
                "referencia": item.get("referencia", ""),
                "foco_ultimos_dias": item.get("ultimos_dias", ""),
            }
        )

    return {
        "status": "plano_gerado",
        "total_dias": dias,
        "total_registros_base": len(dados),
        "plano": plano,
    }


def main():
    dias_arg = sys.argv[1] if len(sys.argv) > 1 else "7"
    print(json.dumps(gerar_plano(dias_arg), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
