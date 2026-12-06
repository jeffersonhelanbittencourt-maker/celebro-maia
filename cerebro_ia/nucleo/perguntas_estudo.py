import unicodedata
from motor_avancado_maia import buscar


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def gerar_perguntas(tema, quantidade=4):
    quantidade = max(1, min(int(quantidade or 4), 8))
    itens = [
        x for x in buscar(tema, limite=quantidade, excluir_ronda=True)
        if "ronda" not in norm(f"{x.get('area', '')} {x.get('id', '')}")
    ]

    linhas = [
        f"PERGUNTAS DE ESTUDO E REFLEXÃO — {tema.upper()}",
        "=" * 42,
    ]

    if not itens:
        linhas.extend([
            f"1. Qual é o princípio essencial sobre '{tema}' que mais precisa de atenção hoje?",
            f"2. Como aplicar '{tema}' na rotina do lar, nas decisões e nos convênios?",
            f"3. De que forma '{tema}' ajuda a manter paz e preparo diante dos últimos dias?",
        ])
        return "\n".join(linhas)

    for idx, it in enumerate(itens[:quantidade], 1):
        titulo = it.get("tema") or tema
        princ = it.get("valor_principio") or it.get("resumo_escritura") or ""
        ud = it.get("ultimos_dias") or ""

        linhas.append(f"{idx}. [{titulo}] Como colocar em prática este ponto: \"{princ}\"?" if princ else f"{idx}. [{titulo}] Como viver este tema hoje com constância?")
        if ud:
            linhas.append(f"   • Reflexão dos últimos dias: {ud}")

    return "\n".join(linhas)
