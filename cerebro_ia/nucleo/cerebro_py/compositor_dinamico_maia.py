import json
import os
import random
import re
import sys
import textwrap
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")
ESTADO_PATH = os.path.join(BASE_DIR, "dados", "exportacoes", "estado_compositor_maia.json")


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def _carregar_estado():
    if os.path.isfile(ESTADO_PATH):
        try:
            with open(ESTADO_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {"ultimo_texto": "", "ultimo_tema": "", "historico_curto": []}


def _salvar_estado(estado):
    os.makedirs(os.path.dirname(ESTADO_PATH), exist_ok=True)
    estado["historico_curto"] = estado.get("historico_curto", [])[-20:]
    with open(ESTADO_PATH, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)


def _carregar_acervo():
    if not os.path.isfile(BASE_JSON_PATH):
        return []
    try:
        with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
            dados = json.load(f)
            return dados if isinstance(dados, list) else []
    except Exception:
        return []


def _selecionar_itens(acervo, consulta, qtd=3):
    if not acervo:
        return []
    q_norm = _normalizar(consulta)
    palavras = [p for p in q_norm.split(" ") if len(p) >= 3]
    pontuados = []
    for item in acervo:
        if not isinstance(item, dict):
            continue
        blob = _normalizar(
            f"{item.get('id', '')} {item.get('area', '')} {item.get('tema', '')} "
            f"{item.get('referencia', '')} {item.get('resumo_escritura', '')} "
            f"{item.get('valor_principio', '')} {item.get('ultimos_dias', '')}"
        )
        score = sum(1 for p in palavras if p in blob)
        if q_norm and q_norm in blob:
            score += 5
        score += random.random() * 0.6
        pontuados.append((score, item))
    pontuados.sort(key=lambda x: x[0], reverse=True)
    escolhidos = [it for sc, it in pontuados if sc >= 1.0][:qtd]
    if not escolhidos:
        escolhidos = [it for _, it in pontuados[:qtd]]
    return escolhidos


def _limpar_espacos(texto):
    texto = re.sub(r"\n{3,}", "\n\n", str(texto or ""))
    return texto.strip()


def _detectar_intencao(pedido):
    norm = _normalizar(pedido)
    if any(k in norm for k in ("diminui", "diminuir", "resume", "resumir", "encurta", "encurtar", "mais curto", "resumo")):
        return "diminuir"
    if any(k in norm for k in ("aumenta", "aumentar", "aprofunda", "aprofundar", "expande", "expandir", "detalha", "detalhar", "mais longo")):
        return "aumentar"
    if any(k in norm for k in ("melhora", "melhorar", "reescreve", "reescrever", "ajusta", "ajustar", "deixa melhor", "arruma", "polir")):
        return "melhorar"
    if any(k in norm for k in ("faz um texto", "fazer um texto", "cria um texto", "criar um texto", "escreve um texto", "escrever um texto", "texto sobre")):
        return "texto_novo"
    return "compor"


def _extrair_assunto_novo(pedido):
    texto = str(pedido or "").strip()
    padroes = [
        r"(?i)^(?:faz|fazer|cria|criar|escreve|escrever)\s+(?:um\s+)?texto\s+(?:sobre|de|para)\s+",
        r"(?i)^texto\s+(?:sobre|de|para)\s+",
        r"(?i)^fala\s+(?:sobre|de)\s+",
        r"(?i)^explica\s+(?:sobre|de)?\s*",
    ]
    assunto = texto
    for pat in padroes:
        assunto = re.sub(pat, "", assunto).strip()
    return assunto or texto


def _compor_texto_base(assunto, itens, modo="compor"):
    aberturas = [
        f"Olhando para **{assunto}**, o que mais importa é entender como a ideia funciona na prática e não só no papel.",
        f"Quando pensamos em **{assunto}**, vale olhar para o sentido profundo por trás disso e para como isso se aplica no dia a dia.",
        f"Sobre **{assunto}**, dá para construir uma leitura bem mais viva conectando princípio, exemplo e aplicação real.",
    ]
    fechamentos = [
        "No fim das contas, clareza e constância valem mais do que pressa ou resposta decorada.",
        "Quando você leva isso para a rotina com calma e intenção, o entendimento deixa de ser teórico e vira direção.",
        "Se quiser, podemos ajustar o tom, resumir esse ponto, aprofundar algum detalhe ou puxar outro ângulo agora.",
    ]

    paragrafos = [random.choice(aberturas)]

    for it in itens:
        tema = str(it.get("tema") or "").strip()
        ref = str(it.get("referencia") or "").strip()
        resumo = str(it.get("resumo_escritura") or "").strip()
        prin = str(it.get("valor_principio") or "").strip()
        ud = str(it.get("ultimos_dias") or "").strip()

        partes = []
        if tema:
            partes.append(f"Um ponto que ajuda a iluminar isso envolve **{tema}**" + (f" ({ref})" if ref else "") + ".")
        if prin:
            partes.append(prin)
        if resumo and modo in ("aumentar", "texto_novo"):
            partes.append(f"Na base de estudo, isso se conecta à ideia de que {resumo[0].lower() + resumo[1:] if len(resumo) > 1 else resumo}")
        if ud and modo in ("aumentar", "compor", "texto_novo"):
            partes.append(f"Considerando o cenário dos últimos dias, {ud[0].lower() + ud[1:] if len(ud) > 1 else ud}")

        if partes:
            paragrafos.append(" ".join(partes))

    if modo == "aumentar":
        paragrafos.append(
            "Aprofundando esse raciocínio: muitas vezes o que trava não é falta de informação solta, "
            "mas a falta de conexão entre o que se lê, o que se sente e o passo simples que dá para dar hoje. "
            "Ao olhar com calma para o contexto, fica mais fácil separar o que é urgente do que é realmente essencial."
        )

    paragrafos.append(random.choice(fechamentos))
    return _limpar_espacos("\n\n".join(paragrafos))


def _diminuir_texto(texto_alvo):
    sentencas = [s.strip() for s in re.split(r"(?<=[.!?])\s+", texto_alvo.replace("\n", " ")) if s.strip()]
    if not sentencas:
        return "Ponto direto: foque no essencial, aja com clareza e dê um passo concreto hoje."
    selecionadas = sentencas[: min(3, len(sentencas))]
    resumo = " ".join(selecionadas)
    return f"Resumo direto:\n\n{resumo}"


def _melhorar_texto(texto_alvo):
    linhas = [ln.strip() for ln in texto_alvo.splitlines() if ln.strip()]
    polidas = []
    for ln in linhas:
        ln_limpa = re.sub(r"\s{2,}", " ", ln)
        if ln_limpa and ln_limpa[-1] not in ".!?":
            ln_limpa += "."
        polidas.append(ln_limpa)
    corpo = "\n\n".join(polidas)
    return (
        f"Versão refinada e mais fluida:\n\n{corpo}\n\n"
        "Se quiser deixar ainda mais curto, mais direto ou com outro foco, é só pedir."
    )


def processar_pedido(pedido, estado=None):
    if estado is None:
        estado = _carregar_estado()

    texto_pedido = str(pedido or "").strip()
    if not texto_pedido:
        return "Me diga o que você quer criar, melhorar, aumentar ou diminuir — e o assunto que você quer trabalhar."

    intencao = _detectar_intencao(texto_pedido)
    acervo = _carregar_acervo()
    ultimo_texto = estado.get("ultimo_texto", "")
    ultimo_tema = estado.get("ultimo_tema", "")

    if intencao == "diminuir":
        base_alvo = ultimo_texto or _compor_texto_base(ultimo_tema or texto_pedido, _selecionar_itens(acervo, ultimo_tema or texto_pedido, 2), "diminuir")
        resultado = _diminuir_texto(base_alvo)
    elif intencao == "aumentar":
        tema_foco = ultimo_tema or texto_pedido
        itens = _selecionar_itens(acervo, tema_foco, 4)
        resultado = _compor_texto_base(tema_foco, itens, modo="aumentar")
    elif intencao == "melhorar":
        base_alvo = ultimo_texto or _compor_texto_base(ultimo_tema or texto_pedido, _selecionar_itens(acervo, ultimo_tema or texto_pedido, 3), "melhorar")
        resultado = _melhorar_texto(base_alvo)
    elif intencao == "texto_novo":
        assunto = _extrair_assunto_novo(texto_pedido)
        itens = _selecionar_itens(acervo, assunto, 3)
        resultado = _compor_texto_base(assunto, itens, modo="texto_novo")
        estado["ultimo_tema"] = assunto
    else:
        assunto = _extrair_assunto_novo(texto_pedido)
        itens = _selecionar_itens(acervo, assunto, 3)
        resultado = _compor_texto_base(assunto, itens, modo="compor")
        estado["ultimo_tema"] = assunto

    estado["ultimo_texto"] = resultado
    estado.setdefault("historico_curto", []).append({"pedido": texto_pedido, "intencao": intencao})
    _salvar_estado(estado)
    return resultado


def loop_interativo():
    estado = _carregar_estado()
    print("==========================================================")
    print("MAIA - COMPOSITOR E CEREBRO DE TEXTO DINAMICO (LOCAL)")
    print("Exemplos: 'faz um texto sobre paz nos ultimos dias'")
    print("          'aumenta isso' | 'diminui isso' | 'melhora isso'")
    print("Comandos: 'sair' para encerrar")
    print("==========================================================\n")

    while True:
        try:
            entrada = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nMAIA: Fechado então, Jeff. Até a próxima!")
            break
        if not entrada:
            continue
        if _normalizar(entrada) in ("sair", "exit", "quit", "tchau"):
            print("MAIA: Beleza, Jeff! Qualquer hora é só chamar.")
            break
        resp = processar_pedido(entrada, estado=estado)
        print(f"\nMAIA:\n{textwrap.fill(resp, width=88) if len(resp) < 220 else resp}\n")


def main():
    if len(sys.argv) > 1:
        print(processar_pedido(" ".join(sys.argv[1:]).strip()))
    else:
        loop_interativo()


if __name__ == "__main__":
    main()
