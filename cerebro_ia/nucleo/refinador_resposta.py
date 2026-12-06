def lapidar_resposta(texto, modo="normal"):
    bruto = (texto or "").strip()
    if not bruto:
        return "Sem conteúdo para refinar no momento."

    linhas_vistas = set()
    limpas = []
    for linha in bruto.splitlines():
        chave = " ".join(linha.lower().split())
        if not chave:
            if limpas and limpas[-1] != "":
                limpas.append("")
            continue
        if chave not in linhas_vistas:
            linhas_vistas.add(chave)
            limpas.append(linha.rstrip())

    resultado = "\n".join(limpas).strip()

    if modo == "diminuir":
        essenciais = [l for l in limpas if l.strip()]
        return "RESUMO DIRETO:\n\n" + "\n".join(essenciais[:6])

    if modo == "aumentar":
        complemento = (
            "\n\nAprofundamento prático:\n"
            "• Conectar o princípio principal a uma decisão concreta desta semana.\n"
            "• Observar como a constância fortalece a paz no lar e nos convênios.\n"
            "• Revisar o aprendizado ao fim do dia para consolidar o progresso."
        )
        if "aprofundamento prático:" not in resultado.lower():
            resultado += complemento

    return resultado
