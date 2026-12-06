import json
import os
import shutil
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PASTA_IMP = os.path.join(RAIZ, "cerebro_ia", "dados", "importacoes")
BASE_JSON = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")


def carregar_base():
    if not os.path.isfile(BASE_JSON):
        return []
    try:
        with open(BASE_JSON, "r", encoding="utf-8") as f:
            d = json.load(f)
        return [x for x in d if isinstance(x, dict)] if isinstance(d, list) else []
    except Exception:
        return []


def salvar_base(itens):
    os.makedirs(os.path.dirname(BASE_JSON), exist_ok=True)
    with open(BASE_JSON, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)


def importar(caminho):
    os.makedirs(PASTA_IMP, exist_ok=True)
    if not caminho or not os.path.isfile(caminho):
        return {"ok": False, "erro": "arquivo_nao_encontrado"}

    nome = os.path.basename(caminho)
    destino = os.path.join(PASTA_IMP, nome)
    if os.path.abspath(caminho) != os.path.abspath(destino):
        shutil.copy2(caminho, destino)

    base = carregar_base()
    ids = {str(x.get("id", "")) for x in base}
    novos = 0

    if nome.lower().endswith(".json"):
        with open(destino, "r", encoding="utf-8") as f:
            dados = json.load(f)
        lista = dados if isinstance(dados, list) else [dados]
        for i, item in enumerate(lista, 1):
            if not isinstance(item, dict):
                continue
            item = dict(item)
            nid = str(item.get("id") or f"imp_{nome}_{i}")
            while nid in ids:
                nid += "_x"
            item["id"] = nid
            item.setdefault("area", "Importado")
            base.append(item)
            ids.add(nid)
            novos += 1
    else:
        with open(destino, "r", encoding="utf-8", errors="ignore") as f:
            linhas = [ln.strip() for ln in f.read().splitlines() if ln.strip()]
        for i in range(0, len(linhas), 4):
            trecho = " ".join(linhas[i:i + 4])
            nid = f"txt_{nome}_{(i // 4) + 1}"
            if nid in ids:
                continue
            base.append({
                "id": nid,
                "area": "Arquivo Externo",
                "tema": f"{nome} ({(i // 4) + 1})",
                "referencia": nome,
                "resumo_escritura": trecho[:350],
                "valor_principio": trecho[:250],
                "ultimos_dias": "Aplicar com calma e constância.",
            })
            ids.add(nid)
            novos += 1

    salvar_base(base)
    return {"ok": True, "adicionados": novos, "total_base": len(base)}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python cerebro_ia/nucleo/importador_arquivos_externos.py /caminho/do/arquivo")
    else:
        print(json.dumps(importar(sys.argv[1]), ensure_ascii=False, indent=2))
