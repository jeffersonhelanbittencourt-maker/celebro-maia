import unicodedata
from motor_avancado_maia import buscar
from memoria_sessao import carregar_sessao, registrar_turno
from roteador_intencao import detectar_intencao
from refinador_resposta import lapidar_resposta


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def responder(mensagem):
    sessao = carregar_sessao()
    rota = detectar_intencao(mensagem, sessao.get("ultimo_tema", ""))
    intencao = rota["intencao"]
    tema = rota["tema"] or "fé e paz"

    excluir_ronda = intencao != "ronda" and "ronda" not in norm(tema)
    itens = buscar(tema, limite=3, excluir_ronda=excluir_ronda)

    if not itens:
        bruto = f"MAIA — {tema}\n\nAinda não encontrei registros específicos para '{tema}'. Tente outro termo ou amplie a base."
    else:
        partes = [f"MAIA ({intencao}) — {tema}", ""]
        for i, it in enumerate(itens, 1):
            titulo = it.get("tema") or f"Item {i}"
            ref = it.get("referencia") or ""
            princ = it.get("valor_principio") or it.get("resumo_escritura") or ""
            partes.append(f"{i}. {titulo}{f' ({ref})' if ref else ''}")
            if princ:
                partes.append(f"   • {princ}")
        bruto = "\n".join(partes)

    modo_refino = "diminuir" if intencao == "diminuir" else ("aumentar" if intencao == "aumentar" else "normal")
    final = lapidar_resposta(bruto, modo=modo_refino)
    registrar_turno(mensagem, tema=tema, intencao=intencao, resumo_resposta=final)
    return final
