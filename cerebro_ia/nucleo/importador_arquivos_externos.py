import datetime
import json
import os
import shutil
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CEREBRO_DIR = os.path.join(RAIZ, "cerebro_ia")
IMPORT_DIR = os.path.join(CEREBRO_DIR, "dados", "importacoes")
BASE_JSON = os.path.join(CEREBRO_DIR, "dados", "base_cerebro.json")


def _carregar_base():
    if os.path.isfile(BASE_JSON):
        try:
            with open(BASE_JSON, "r", encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, list):
                return d
        except Exception:
            pass
    return []


def _salvar_base(itens):
    os.makedirs(os.path.dirname(BASE_JSON), exist_ok=True)
    with open(BASE_JSON, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)


def importar_arquivo(caminho_origem):
    os.makedirs(IMPORT_DIR, exist_ok=True)
    if not caminho_origem or not os.path.isfile(caminho_origem):
        return {"status": "arquivo_nao_encontrado", "caminho": caminho_origem}

    nome = os.path.basename(caminho_origem)
    destino = os.path.join(IMPORT_DIR, nome)
    if os.path.abspath(caminho_origem) != os.path.abspath(destino):
        shutil.copy2(caminho_origem, destino)

    base = _carregar_base()
    ids_existentes = {str(x.get("id", "")) for x in base if isinstance(x, dict)}
    adicionados = 0
    agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    ext = os.path.splitext(nome)[1].lower()
    if ext == ".json":
        try:
            with open(destino, "r", encoding="utf-8") as f:
                conteudo = json.load(f)
            lista = conteudo if isinstance(conteudo, list) else [conteudo]
            for idx, item in enumerate(lista, 1):
                if not isinstance(item, dict):
                    continue
                novo_id = str(item.get("id") or f"imp_{nome}_{idx}_{adicionados + 1}")
                if novo_id in ids_existentes:
                    novo_id = f"{novo_id}_{adicionados + 1}"
                item_copia = dict(item)
                item_copia["id"] = novo_id
                item_copia.setdefault("area", "Importado")
                item_copia.setdefault("tema", nome)
                item_copia.setdefault("importado_em", agora)
                base.append(item_copia)
                ids_existentes.add(novo_id)
                adicionados += 1
        except Exception as e:
            return {"status": "erro_json", "erro": str(e), "copiado_para": destino}
    else:
        with open(destino, "r", encoding="utf-8", errors="ignore") as f:
            linhas = [ln.strip() for ln in f.read().splitlines() if ln.strip()]
        trechos = [" ".join(linhas[i:i + 5]) for i in range(0, len(linhas), 5)]
        for idx, trecho in enumerate(trechos[:40], 1):
            novo_id = f"txt_{nome}_{idx}"
            if novo_id in ids_existentes:
                continue
            base.append({
                "id": novo_id,
                "area": "Arquivo Externo",
                "tema": f"{nome} — Parte {idx}",
                "referencia": nome,
                "resumo_escritura": trecho[:400],
                "valor_principio": trecho[:280],
                "ultimos_dias": "Aplicar com discernimento e constância.",
                "importado_em": agora,
            })
            ids_existentes.add(novo_id)
            adicionados += 1

    _salvar_base(base)
    return {
        "status": "importado",
        "arquivo": destino,
        "itens_adicionados": adicionados,
        "total_base": len(base),
    }


def main():
    if len(sys.argv) < 2:
        os.makedirs(IMPORT_DIR, exist_ok=True)
        print(f"Pasta de importação pronta em: {IMPORT_DIR}")
        print("Uso: python cerebro_ia/nucleo/importador_arquivos_externos.py /caminho/do/arquivo.txt_ou_json")
        return
    print(json.dumps(importar_arquivo(sys.argv[1]), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
