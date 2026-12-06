import json
import sys
import unicodedata

from motor_avancado_maia import buscar_ranqueado, carregar_itens


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return " ".join(t.split())


def gerar_plano_estudo(tema, dias=5, incluir_ronda=False):
    dias = max(1, min(int(dias or 5), 14))
    itens = buscar_ranqueado(tema, limite=max(dias * 2, 6), excluir_ronda=not incluir_ronda)
    if not itens:
        itens = carregar_itens()[:dias]

    linhas = [
        f"PLANO DE ESTUDO ESTRUTURADO — {tema.upper()}",
        "=" * 44,
        f"Duração: {dias} etapa(s)/dia(s) | Ronda separada: {'incluída' if incluir_ronda else 'fora do fluxo padrão'}",
        "",
    ]

    for d in range(1, dias + 1):
        it = itens[(d - 1) % len(itens)] if itens else {}
        area = it.get("area") or "Estudo"
        titulo_item = it.get("tema") or tema
        ref = it.get("referencia") or ""
        principio = it.get("valor_principio") or it.get("resumo_escritura") or "Refletir sobre o princípio central."
        ultimos = it.get("ultimos_dias") or "Observar como este princípio fortalece a paz e o preparo."

        linhas.extend([
            f"Etapa {d}: {titulo_item} [{area}]",
            f"  • Referência: {ref}",
            f"  • Foco doutrinário/prático: {principio}",
            f"  • Conexão últimos dias: {ultimos}",
            f"  • Passo do dia: registrar uma anotação breve e aplicar uma ação simples.",
            "",
        ])

    return "\n".join(linhas).strip()


def mapear_conexoes(tema, limite=5):
    itens = buscar_ranqueado(tema, limite=limite, excluir_ronda=False)
    if not itens:
        return f"Sem conexões encontradas para '{tema}' na base atual."

    linhas = [f"CONEXÕES TEMÁTICAS — {tema}", "-" * 36]
    for i, it in enumerate(itens, 1):
        linhas.append(
            f"{i}. {it.get('tema', '')} ({it.get('area', '')}) -> {it.get('referencia', '')}\n"
            f"   Princípio: {it.get('valor_principio', '')}\n"
            f"   Últimos dias: {it.get('ultimos_dias', '')}"
        )
    return "\n\n".join(linhas)


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "plano"
    tema = " ".join(sys.argv[2:]).strip() if len(sys.argv) > 2 else "fé e convênios"
    if modo == "conexoes":
        print(mapear_conexoes(tema))
    else:
        print(gerar_plano_estudo(tema, dias=5, incluir_ronda=False))


if __name__ == "__main__":
    main()
