import json
import os
import re
import unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE_JSON = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def enriquecer():
    if not os.path.isfile(BASE_JSON):
        return {"ok": False, "motivo": "base_cerebro.json nao encontrada"}
    with open(BASE_JSON, "r", encoding="utf-8") as f:
        itens = json.load(f)
    if not isinstance(itens, list):
        return {"ok": False, "motivo": "formato invalido"}

    atualizados = 0
    for it in itens:
        if not isinstance(it, dict):
            continue
        blob = norm(" ".join(str(it.get(k, "")) for k in ("area", "tema", "referencia", "resumo_escritura", "valor_principio", "ultimos_dias")))
        palavras = sorted(set(re.findall(r"[a-z]{4,}", blob)))[:18]
        it["tags_busca"] = palavras
        atualizados += 1

    with open(BASE_JSON, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)

    return {"ok": True, "itens_enriquecidos": atualizados}


if __name__ == "__main__":
    print(json.dumps(enriquecer(), ensure_ascii=False, indent=2))
