import unicodedata
from motor_avancado_maia import buscar


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def gerar_checklist(tema, limite=4):
    itens = [
        x for x in buscar(tema, limite=limite, excluir_ronda=True)
        if "ronda" not in norm(f"{x.get('area', '')} {x.get('id', '')}")
    ]

    linhas = [
        f"CHECKLIST PRÁTICO — {tema.upper()}",
        "=" * 38,
        f"[ ] Ler e destacar o ponto central sobre '{tema}'.",
    ]

    if itens:
        for it in itens:
            princ = it.get("valor_principio") or it.get("resumo_escritura") or it.get("tema") or ""
            if princ:
                linhas.append(f"[ ] Praticar: {princ}")
    else:
        linhas.append(f"[ ] Definir uma atitude concreta ligada a '{tema}' para hoje.")

    linhas.extend([
        "[ ] Compartilhar ou aplicar o aprendizado no lar e nas decisões diárias.",
        "[ ] Revisar ao fim do dia o que trouxe mais paz e clareza.",
    ])

    return "\n".join(linhas)
