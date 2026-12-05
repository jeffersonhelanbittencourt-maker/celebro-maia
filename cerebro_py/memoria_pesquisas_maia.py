import json
import os
import sys
import unicodedata
from datetime import datetime

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from busca_inteligente_sinonimos import buscar_inteligente  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
MEM_PATH = os.path.join(BASE_DIR, "dados", "exportacoes", "memoria_pesquisas.json")


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def _carregar_memoria():
    if os.path.isfile(MEM_PATH):
        try:
            with open(MEM_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {"total_buscas": 0, "contagem_termos": {}, "historico_buscas": []}


def _salvar_memoria(mem):
    os.makedirs(os.path.dirname(MEM_PATH), exist_ok=True)
    mem["historico_buscas"] = mem.get("historico_buscas", [])[-50:]
    with open(MEM_PATH, "w", encoding="utf-8") as f:
        json.dump(mem, f, ensure_ascii=False, indent=2)


def pesquisar_e_memorizar(consulta, limite=6):
    res = buscar_inteligente(consulta, limite=limite)
    mem = _carregar_memoria()

    chave = _normalizar(consulta) or "geral"
    mem["total_buscas"] = int(mem.get("total_buscas", 0)) + 1
    contagem = mem.setdefault("contagem_termos", {})
    contagem[chave] = int(contagem.get(chave, 0)) + 1

    ids_achados = [r.get("id", "") for r in (res.get("resultados") or []) if r.get("id")]
    mem.setdefault("historico_buscas", []).append(
        {
            "em": datetime.now().isoformat(timespec="seconds"),
            "consulta": consulta,
            "total_encontrados": res.get("total_encontrados", 0),
            "ids": ids_achados,
        }
    )
    _salvar_memoria(mem)

    return {
        "status": "pesquisa_memorizada",
        "consulta": consulta,
        "vezes_buscado": contagem[chave],
        "total_buscas_historico": mem["total_buscas"],
        "resultado": res,
    }


def main():
    consulta = " ".join(sys.argv[1:]).strip()
    if not consulta:
        print(json.dumps(_carregar_memoria(), ensure_ascii=False, indent=2))
        return
    print(json.dumps(pesquisar_e_memorizar(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
