import csv
import json
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")
CSV_OUT_PATH = os.path.join(BASE_DIR, "dados", "catalogo_cerebro.csv")


def exportar_csv():
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "arquivo_csv": ""}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "arquivo_csv": ""}

    os.makedirs(os.path.dirname(CSV_OUT_PATH), exist_ok=True)
    colunas = ["id", "area", "tema", "referencia", "arquivo_origem"]

    with open(CSV_OUT_PATH, "w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=colunas)
        writer.writeheader()
        for item in dados:
            if not isinstance(item, dict):
                continue
            writer.writerow({col: item.get(col, "") for col in colunas})

    return {
        "status": "csv_exportado",
        "arquivo_csv": CSV_OUT_PATH,
        "total_linhas": len(dados),
    }


if __name__ == "__main__":
    print(json.dumps(exportar_csv(), ensure_ascii=False, indent=2))
