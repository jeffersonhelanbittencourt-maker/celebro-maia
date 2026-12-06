import json
import math
import os
import re
import unicodedata

from corretor_e_refinador import corrigir_texto

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE_JSON = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")

SINONIMOS = {
    "fe": ["confianca", "testemunho", "firmeza"],
    "paz": ["calma", "serenidade", "consolo"],
    "oracao": ["orar", "suplica", "falar com deus"],
    "convenio": ["promessa", "alianca", "templo"],
    "ronda": ["vigilancia", "atencao", "cuidado"],
    "hino": ["musica", "louvor", "cantico"],
}


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def expandir(consulta):
    tokens = re.findall(r"[a-z0-9]{2,}", norm(consulta))
    exp = set(tokens)
    for tok in tokens:
        for k, vals in SINONIMOS.items():
            if tok == k or tok in vals:
                exp.add(k)
                exp.update(vals)
    return tokens, sorted(exp)


def carregar_base():
    if not os.path.isfile(BASE_JSON):
        return []
    try:
        with open(BASE_JSON, "r", encoding="utf-8") as f:
            d = json.load(f)
        return [x for x in d if isinstance(x, dict)] if isinstance(d, list) else []
    except Exception:
        return []


def buscar(consulta, limite=4, excluir_ronda=False):
    itens = carregar_base()
    if not itens:
        return []
    diretos, exp = expandir(consulta)
    docs = []
    df = {t: 0 for t in exp}
    for it in itens:
        blob = norm(f"{it.get('id','')} {it.get('area','')} {it.get('tema','')} {it.get('referencia','')} {it.get('resumo_escritura','')} {it.get('valor_principio','')} {it.get('ultimos_dias','')}")
        if excluir_ronda and "ronda" in norm(f"{it.get('area','')} {it.get('id','')}"):
            continue
        docs.append((it, blob))
        for t in exp:
            if t in blob:
                df[t] += 1
    n_docs = max(len(docs), 1)
    ranque = []
    for it, blob in docs:
        score = 0.0
        for t in exp:
            freq = len(re.findall(r"\b" + re.escape(t) + r"\b", blob))
            if freq:
                idf = math.log((1.0 + n_docs) / (1.0 + df.get(t, 0))) + 1.0
                score += (1.0 + math.log(1.0 + freq)) * idf * (2.0 if t in diretos else 1.0)
        if score > 0:
            ranque.append((score, it))
    ranque.sort(key=lambda x: x[0], reverse=True)
    return [it for _, it in ranque[:limite]]


def responder(consulta, modo="normal", limite=3):
    corrigida = corrigir_texto(consulta) or consulta
    itens = buscar(corrigida, limite=limite, excluir_ronda=False)
    if not itens:
        return f"Tema: {corrigida}\nNenhum item encontrado na base atual."
    partes = []
    for i, it in enumerate(itens, 1):
        if modo == "curto":
            partes.append(f"{i}. {it.get('tema','')} ({it.get('referencia','')}) — {it.get('valor_principio','')}")
        elif modo == "expandido":
            partes.append(
                f"{i}. [{it.get('area','')}] {it.get('tema','')} ({it.get('referencia','')})\n"
                f"   • Princípio: {it.get('valor_principio','')}\n"
                f"   • Últimos dias: {it.get('ultimos_dias','')}"
            )
        else:
            partes.append(f"{i}. {it.get('tema','')}: {it.get('valor_principio','')}")
    return f"MAIA — {corrigida}\n\n" + "\n\n".join(partes)
