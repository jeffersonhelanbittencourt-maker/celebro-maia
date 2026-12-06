import unicodedata


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def detectar_intencao(mensagem, ultimo_tema=""):
    texto = (mensagem or "").strip()
    n = norm(texto)

    if any(p in n for p in ("diminui", "mais curto", "resumo curto", "resume")):
        return {"intencao": "diminuir", "tema": ultimo_tema or texto}

    if any(p in n for p in ("aumenta", "aprofund", "detalha", "mais completo")):
        return {"intencao": "aumentar", "tema": ultimo_tema or texto}

    if n.startswith("ronda") or " na ronda" in n or " da ronda" in n:
        tema = n.replace("ronda", "", 1).strip(" :-")
        return {"intencao": "ronda", "tema": tema or ultimo_tema or "vigilancia"}

    if any(p in n for p in ("hino", "musica", "música", "cantico", "cântico", "louvor")):
        tema = n
        for p in ("hino sobre", "musica sobre", "música sobre", "hino", "musica", "música"):
            tema = tema.replace(p, " ")
        tema = " ".join(tema.split())
        return {"intencao": "musicas", "tema": tema or ultimo_tema or "fe"}

    if any(p in n for p in ("pergunta", "perguntas", "reflexao", "reflexão", "refletir")):
        tema = n
        for p in ("perguntas sobre", "pergunta sobre", "reflexao sobre", "reflexão sobre", "perguntas", "reflexao", "reflexão"):
            tema = tema.replace(p, " ")
        tema = " ".join(tema.split())
        return {"intencao": "perguntas", "tema": tema or ultimo_tema or "fe e paz"}

    if any(p in n for p in ("esboco", "esboço", "roteiro", "fala", "discurso", "mensagem")):
        return {"intencao": "esboco", "tema": ultimo_tema or texto}

    if " x " in f" {n} " or " vs " in f" {n} " or "compar" in n:
        return {"intencao": "comparar", "tema": texto}

    if any(p in n for p in ("checklist", "passo a passo", "pratica", "prática", "como aplicar")):
        return {"intencao": "checklist", "tema": ultimo_tema or texto}

    tema_limpo = texto if texto else ultimo_tema
    return {"intencao": "conversa", "tema": tema_limpo}
