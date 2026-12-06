import os
import json

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CEREBRO = os.path.join(RAIZ, "cerebro_ia")


def verificar():
    pastas = [
        "nucleo",
        "ronda",
        "musicas",
        "pdfs",
        "motor_go",
        "dados",
        "backend",
    ]
    status_pastas = {}
    for p in pastas:
        caminho = os.path.join(CEREBRO, p)
        os.makedirs(caminho, exist_ok=True)
        status_pastas[p] = {
            "existe": os.path.isdir(caminho),
            "itens": len(os.listdir(caminho)),
        }

    base_json = os.path.join(CEREBRO, "dados", "base_cerebro.json")
    total_itens_base = 0
    if os.path.isfile(base_json):
        try:
            with open(base_json, "r", encoding="utf-8") as f:
                dados = json.load(f)
                if isinstance(dados, list):
                    total_itens_base = len(dados)
        except Exception:
            total_itens_base = 0

    return {
        "cerebro_dir": CEREBRO,
        "pastas": status_pastas,
        "total_itens_base": total_itens_base,
    }


def main():
    res = verificar()
    print("MAPA DO CÉREBRO DA IA")
    print("=" * 34)
    print(f"Pasta central: {res['cerebro_dir']}")
    print(f"Itens na base: {res['total_itens_base']}")
    for nome, info in res["pastas"].items():
        print(f"  - {nome:<10}: {info['itens']} item(ns)")


if __name__ == "__main__":
    main()
