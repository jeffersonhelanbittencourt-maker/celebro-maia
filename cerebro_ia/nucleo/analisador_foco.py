from collections import Counter
import unicodedata
from motor_avancado_maia import buscar


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def analisar_foco(consulta, limite=5):
    itens = buscar(consulta, limite=limite, excluir_ronda=False)
    if not itens:
        return {
            "consulta": consulta,
            "total": 0,
            "areas_dominantes": [],
            "resumo": f"Nenhum item encontrado para '{consulta}'.",
        }

    cont_areas = Counter()
    temas = []
    for it in itens:
        area = (it.get("area") or "Geral").strip()
        tema = (it.get("tema") or "Sem tema").strip()
        cont_areas[area] += 1
        if tema not in temas:
            temas.append(tema)

    dominantes = [f"{a} ({q})" for a, q in cont_areas.most_common(3)]
    resumo = (
        f"Foco em '{consulta}': {len(itens)} item(ns) relevante(s) | "
        f"Áreas: {', '.join(dominantes)} | "
        f"Temas: {', '.join(temas[:4])}"
    )
    return {
        "consulta": consulta,
        "total": len(itens),
        "areas_dominantes": dominantes,
        "temas": temas,
        "resumo": resumo,
    }
