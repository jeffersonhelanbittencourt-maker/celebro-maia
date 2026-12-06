from motor_avancado_maia import buscar, carregar_base


def gerar_plano(tema, dias=5):
    dias = max(1, min(int(dias or 5), 10))
    itens = buscar(tema, limite=max(dias, 4), excluir_ronda=True)
    if not itens:
        itens = [
            x for x in carregar_base()
            if "ronda" not in f"{x.get('area','')} {x.get('id','')}".lower()
        ][:dias]

    linhas = [f"PLANO DE ESTUDO — {tema.upper()} ({dias} DIA(S))", "=" * 38]
    for d in range(1, dias + 1):
        it = itens[(d - 1) % len(itens)] if itens else {}
        linhas.append(
            f"Dia {d}: {it.get('tema') or tema}\n"
            f"  • Princípio: {it.get('valor_principio') or 'Refletir com calma.'}\n"
            f"  • Últimos dias: {it.get('ultimos_dias') or 'Manter paz e preparo.'}"
        )
    return "\n\n".join(linhas)
