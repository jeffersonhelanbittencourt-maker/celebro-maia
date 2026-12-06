import unicodedata
from motor_avancado_maia import buscar


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def montar_esboco(tema, limite=3):
    itens = [
        x for x in buscar(tema, limite=limite, excluir_ronda=True)
        if "ronda" not in norm(f"{x.get('area', '')} {x.get('id', '')}")
    ]

    linhas = [
        f"ESBOÇO ESTRUTURADO — {tema.upper()}",
        "=" * 40,
        f"1. Introdução: apresentar '{tema}' de forma simples e próxima.",
        "2. Pontos principais:",
    ]

    if itens:
        for i, it in enumerate(itens, 1):
            titulo = it.get("tema") or f"Ponto {i}"
            ref = it.get("referencia") or ""
            princ = it.get("valor_principio") or it.get("resumo_escritura") or ""
            linhas.append(f"   • {titulo}{f' ({ref})' if ref else ''}: {princ}")
    else:
        linhas.append(f"   • Destacar o valor central de '{tema}' e como ele fortalece a vida diária.")

    linhas.extend([
        "3. Aplicação prática: escolher um passo concreto para viver esta semana.",
        "4. Encerramento: resumir a ideia principal e concluir com paz e gratidão.",
    ])

    return "\n".join(linhas)
