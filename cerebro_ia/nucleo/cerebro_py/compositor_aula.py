def _limpar(texto):
    return " ".join(str(texto or "").split()).strip()


def compor_aula_detalhada(consulta, matches):
    if not matches:
        return (
            f"Ainda não encontrei um registro específico para '{_limpar(consulta)}' na base atual. "
            "Você pode adicionar novas partes em dados/importacoes/, rodar a sincronização e perguntar novamente."
        )

    principal = matches[0]
    complementares = matches[1:3]

    tema = _limpar(principal.get("tema", "")) or "Princípio do Evangelho"
    area = _limpar(principal.get("area", "")) or "Estudo do Evangelho"
    ref = _limpar(principal.get("referencia", ""))
    escritura = _limpar(principal.get("resumo_escritura", ""))
    valor = _limpar(principal.get("valor_principio", ""))
    ultimos_dias = _limpar(principal.get("ultimos_dias", ""))

    blocos = [
        f"Tema central: {tema} — Área: {area}.",
        f"Base escriturística ({ref}): {escritura}" if ref else f"Base escriturística: {escritura}",
        f"Valor e princípio vivo: {valor}",
        f"Leitura para os últimos dias: {ultimos_dias}",
    ]

    if complementares:
        conexoes = []
        for item in complementares:
            c_tema = _limpar(item.get("tema", ""))
            c_ref = _limpar(item.get("referencia", ""))
            c_valor = _limpar(item.get("valor_principio", ""))
            conexoes.append(f"{c_tema} ({c_ref}): {c_valor}")
        blocos.append("Conexões que ampliam o estudo:\n- " + "\n- ".join(conexoes))

    blocos.append(
        "Aplicação e reflexão para hoje: "
        f"Como aplicar '{tema}' nas escolhas reais desta semana, mantendo a mente firme e o coração em paz?"
    )

    return "\n\n".join(b for b in blocos if b)
