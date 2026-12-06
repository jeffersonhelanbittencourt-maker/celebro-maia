import difflib
import json
import os
import re
import unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE_JSON = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")
VOCAB_PADRAO = {"fe", "paz", "oracao", "convenio", "ronda", "hino", "musica", "roteiro", "estudo", "familia", "ultimos", "dias"}


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def vocabulario():
    v = set(VOCAB_PADRAO)
    if os.path.isfile(BASE_JSON):
        try:
            with open(BASE_JSON, "r", encoding="utf-8") as f:
                itens = json.load(f)
            if isinstance(itens, list):
                for it in itens:
                    if isinstance(it, dict):
                        for p in re.findall(r"[a-z]{3,}", norm(f"{it.get('area','')} {it.get('tema','')}")):
                            v.add(p)
        except Exception:
            pass
    return sorted(v)


def corrigir_texto(texto):
    v = vocabulario()
    out = []
    for tok in re.findall(r"[A-Za-zÀ-ÿ]+|\s+|[^\sA-Za-zÀ-ÿ]+", str(texto or "")):
        if re.match(r"^[A-Za-zÀ-ÿ]+$", tok) and len(norm(tok)) > 2 and norm(tok) not in v:
            m = difflib.get_close_matches(norm(tok), v, n=1, cutoff=0.72)
            out.append(m[0] if m else tok)
        else:
            out.append(tok)
    return "".join(out).strip()


def refinar_mensagem(rascunho, tom="sereno"):
    base = corrigir_texto(rascunho)
    if not base:
        return ""
    if base[-1] not in ".!?":
        base += "."
    base = base[0].upper() + base[1:]
    if tom == "acolhedor":
        return f"Olá! Passando com carinho: {base}"
    if tom == "direto":
        return base
    return f"{base} Seguimos com paz e atenção."
