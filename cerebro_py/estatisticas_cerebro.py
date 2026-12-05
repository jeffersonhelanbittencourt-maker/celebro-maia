import json
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def calcular_estatisticas():
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada"}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido"}

    por_area = {}
    por_arquivo = {}
    total_discursos = 0
    total_links = 0
    total_videos = 0

    for item in dados:
        if not isinstance(item, dict):
            continue
        area = str(item.get("area", "Sem Área")).strip() or "Sem Área"
        origem = str(item.get("arquivo_origem", "desconhecido")).strip() or "desconhecido"
        por_area[area] = por_area.get(area, 0) + 1
        por_arquivo[origem] = por_arquivo.get(origem, 0) + 1

        if isinstance(item.get("discursos"), list):
            total_discursos += len(item["discursos"])
        if isinstance(item.get("links"), list):
            total_links += len(item["links"])
        if isinstance(item.get("videos_pt"), list):
            total_videos += len(item["videos_pt"])

    return {
        "status": "ok",
        "total_registros": len(dados),
        "por_area": por_area,
        "por_arquivo_origem": por_arquivo,
        "total_discursos": total_discursos,
        "total_links": total_links,
        "total_videos_pt": total_videos,
    }


if __name__ == "__main__":
    print(json.dumps(calcular_estatisticas(), ensure_ascii=False, indent=2))
