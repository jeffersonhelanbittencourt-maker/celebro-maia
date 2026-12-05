import glob
import json
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def auditar():
    arquivos = sorted(glob.glob(os.path.join(IMPORT_DIR, "*.json")))
    ids_vistos = set()
    duplicados = []
    incompletos = []
    total_itens_importacao = 0

    campos_obrigatorios = ["id", "tema", "referencia", "resumo_escritura", "valor_principio", "ultimos_dias"]

    for arq in arquivos:
        with open(arq, "r", encoding="utf-8") as f:
            conteudo = json.load(f)
        if not isinstance(conteudo, list):
            incompletos.append({"arquivo": os.path.basename(arq), "erro": "nao_e_lista"})
            continue

        for item in conteudo:
            total_itens_importacao += 1
            if not isinstance(item, dict):
                incompletos.append({"arquivo": os.path.basename(arq), "erro": "item_invalido"})
                continue

            rid = str(item.get("id", "")).strip()
            if rid in ids_vistos:
                duplicados.append({"id": rid, "arquivo": os.path.basename(arq)})
            else:
                ids_vistos.add(rid)

            faltando = [c for c in campos_obrigatorios if not str(item.get(c, "")).strip()]
            if faltando:
                incompletos.append({"id": rid, "arquivo": os.path.basename(arq), "faltando": faltando})

    total_base_json = 0
    if os.path.isfile(BASE_JSON_PATH):
        with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
            base_dados = json.load(f)
        if isinstance(base_dados, list):
            total_base_json = len(base_dados)

    return {
        "status": "auditoria_concluida",
        "arquivos_importacao": len(arquivos),
        "total_itens_importacao": total_itens_importacao,
        "total_base_cerebro_json": total_base_json,
        "ids_unicos": len(ids_vistos),
        "duplicados": duplicados,
        "incompletos": incompletos,
        "integridade_ok": (len(duplicados) == 0 and len(incompletos) == 0),
    }


if __name__ == "__main__":
    print(json.dumps(auditar(), ensure_ascii=False, indent=2))
