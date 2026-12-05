import glob
import json
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMPORT_DIR = os.path.join(BASE_DIR, "dados", "importacoes")

CAMPOS_OBRIGATORIOS = [
    "id",
    "area",
    "tema",
    "referencia",
    "resumo_escritura",
    "valor_principio",
    "ultimos_dias",
]


def validar_importacoes():
    arquivos = sorted(glob.glob(os.path.join(IMPORT_DIR, "*.json")))
    ids_vistos = {}
    problemas = []
    total_itens = 0

    for caminho in arquivos:
        nome = os.path.basename(caminho)
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)
        except Exception as exc:
            problemas.append(f"{nome}: erro ao ler JSON ({exc})")
            continue

        if not isinstance(dados, list):
            problemas.append(f"{nome}: raiz precisa ser uma lista JSON")
            continue

        for idx, item in enumerate(dados):
            total_itens += 1
            if not isinstance(item, dict):
                problemas.append(f"{nome} [item {idx}]: registro não é um objeto")
                continue

            item_id = str(item.get("id", "")).strip()
            if not item_id:
                problemas.append(f"{nome} [item {idx}]: campo 'id' vazio")
            elif item_id in ids_vistos:
                problemas.append(
                    f"{nome} ({item_id}): ID duplicado (já visto em {ids_vistos[item_id]})"
                )
            else:
                ids_vistos[item_id] = nome

            for campo in CAMPOS_OBRIGATORIOS:
                valor = item.get(campo)
                if not isinstance(valor, str) or not valor.strip():
                    problemas.append(f"{nome} ({item_id or idx}): campo '{campo}' ausente ou vazio")

            for campo_lista in ("discursos", "links", "videos_pt"):
                if campo_lista in item and not isinstance(item[campo_lista], list):
                    problemas.append(
                        f"{nome} ({item_id or idx}): campo '{campo_lista}' deve ser uma lista"
                    )

    return {
        "valido": len(problemas) == 0,
        "arquivos_verificados": len(arquivos),
        "total_registros": total_itens,
        "ids_unicos": len(ids_vistos),
        "problemas": problemas,
    }


if __name__ == "__main__":
    print(json.dumps(validar_importacoes(), ensure_ascii=False, indent=2))
