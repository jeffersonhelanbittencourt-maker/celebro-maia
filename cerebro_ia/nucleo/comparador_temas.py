import unicodedata
from motor_avancado_maia import buscar


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def comparar(tema_a, tema_b, limite=2):
    a_itens = [
        x for x in buscar(tema_a, limite=limite, excluir_ronda=True)
        if "ronda" not in norm(f"{x.get('area', '')} {x.get('id', '')}")
    ]
    b_itens = [
        x for x in buscar(tema_b, limite=limite, excluir_ronda=True)
        if "ronda" not in norm(f"{x.get('area', '')} {x.get('id', '')}")
    ]

    linhas = [
        f"COMPARATIVO — '{tema_a}' x '{tema_b}'",
        "=" * 42,
        f"\n[{tema_a.upper()}]",
    ]
    if a_itens:
        for it in a_itens:
            linhas.append(f"• {it.get('tema', '')}: {it.get('valor_principio') or it.get('resumo_escritura') or ''}")
    else:
        linhas.append(f"• Sem itens diretos na base para '{tema_a}'.")

    linhas.append(f"\n[{tema_b.upper()}]")
    if b_itens:
        for it in b_itens:
            linhas.append(f"• {it.get('tema', '')}: {it.get('valor_principio') or it.get('resumo_escritura') or ''}")
    else:
        linhas.append(f"• Sem itens diretos na base para '{tema_b}'.")

    linhas.append("\nPonto de convergência: ambos fortalecem a vida espiritual, o lar e o preparo no dia a dia.")
    return "\n".join(linhas)
