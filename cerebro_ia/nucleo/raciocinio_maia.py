import unicodedata
from motor_avancado_maia import buscar, carregar_base


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def e_ronda(item):
    blob = norm(f"{item.get('area', '')} {item.get('tema', '')} {item.get('id', '')}")
    return "ronda" in blob


def sintetizar_tema(pergunta, estilo="completo", limite=4):
    itens = buscar(pergunta, limite=limite, excluir_ronda=False)
    if not itens:
        base = [x for x in carregar_base() if not e_ronda(x)]
        itens = base[:min(limite, len(base))]

    if not itens:
        return (
            f"MAIA — Análise de tema: {pergunta}\n\n"
            "Ainda não há registros carregados na base. Importe arquivos ou gere a base embutida para ampliar o repertório."
        )

    principios = []
    ultimos = []
    areas = []

    for it in itens:
        area = (it.get("area") or "Acervo").strip()
        tema = (it.get("tema") or "Registro").strip()
        ref = (it.get("referencia") or "").strip()
        princ = (it.get("valor_principio") or it.get("resumo_escritura") or "").strip()
        ud = (it.get("ultimos_dias") or "").strip()

        if area not in areas:
            areas.append(area)
        if princ:
            principios.append(f"• {tema}{f' ({ref})' if ref else ''}: {princ}")
        if ud and not e_ronda(it):
            ultimos.append(f"• {tema}: {ud}")

    if estilo == "curto":
        resumo_curto = principios[:2] if principios else ["• Refletir sobre o tema com clareza e constância."]
        return f"MAIA — Síntese direta ({pergunta})\n\n" + "\n".join(resumo_curto)

    blocos = [
        f"MAIA — Raciocínio e Síntese: {pergunta}",
        f"Áreas conectadas: {', '.join(areas[:4])}" if areas else "",
        "\nPrincípios centrais identificados:",
        "\n".join(principios) if principios else "• Focar no princípio essencial e aplicá-lo com simplicidade.",
    ]

    if ultimos:
        blocos.extend(["\nConexão com os últimos dias:", "\n".join(ultimos[:3])])

    if estilo == "profundo":
        blocos.extend([
            "\nDirecionamento prático:",
            "1. Escolher um princípio para viver hoje em atitudes concretas.",
            "2. Observar como isso fortalece a paz, o lar e a fidelidade aos convênios.",
            "3. Registrar uma anotação curta para acompanhar seu progresso nos próximos dias.",
        ])

    return "\n".join(b for b in blocos if b != "")
