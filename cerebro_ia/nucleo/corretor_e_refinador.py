import difflib
import json
import os
import re
import sys
import unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE_JSON = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")

DICIONARIO_BASE = {
    "fe", "paz", "oracao", "oracoes", "convenio", "convenios", "arrependimento",
    "perdao", "esperanca", "caridade", "servico", "familia", "lar", "profecia",
    "profecias", "ultimos", "dias", "preparacao", "preparo", "ronda", "vigilancia",
    "cuidado", "escuta", "hino", "hinos", "musica", "musicas", "jovens", "criancas",
    "escrituras", "liahona", "conferencia", "geral", "doutrina", "mandamentos",
    "testemunho", "espirito", "revelacao", "humildade", "mansidao", "coragem",
    "lideranca", "ministerio", "ministracao", "mensagem", "roteiro", "estudo",
    "plano", "resumo", "ampliacao", "favoritos", "salvar", "site", "app"
}


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return " ".join(t.split())


def _vocabulario_acervo():
    vocab = set(DICIONARIO_BASE)
    if os.path.isfile(BASE_JSON):
        try:
            with open(BASE_JSON, "r", encoding="utf-8") as f:
                itens = json.load(f)
            if isinstance(itens, list):
                for it in itens:
                    if not isinstance(it, dict):
                        continue
                    blob = f"{it.get('area', '')} {it.get('tema', '')} {it.get('valor_principio', '')}"
                    for tok in re.findall(r"[a-z]{3,}", norm(blob)):
                        vocab.add(tok)
        except Exception:
            pass
    return sorted(vocab)


def analisar_texto(texto):
    vocab = _vocabulario_acervo()
    tokens = re.findall(r"[A-Za-zÀ-ÿ0-9_]+|[^\sA-Za-zÀ-ÿ0-9_]+", str(texto or ""))
    sugestoes = []
    desconhecidas = []
    reconstruido = []

    for tok in tokens:
        if not re.match(r"^[A-Za-zÀ-ÿ]+$", tok):
            reconstruido.append(tok)
            continue
        t_norm = norm(tok)
        if len(t_norm) <= 2 or t_norm in vocab:
            reconstruido.append(tok)
            continue

        matches = difflib.get_close_matches(t_norm, vocab, n=3, cutoff=0.72)
        if matches:
            melhor = matches[0]
            sugestoes.append({"original": tok, "sugerida": melhor, "alternativas": matches})
            reconstruido.append(melhor)
        else:
            desconhecidas.append(tok)
            reconstruido.append(tok)

    texto_corrigido = "".join(reconstruido)
    texto_corrigido = re.sub(r"\s+([,.;:!?])", r"\1", texto_corrigido).strip()

    return {
        "original": texto,
        "corrigido": texto_corrigido,
        "correcoes": sugestoes,
        "nao_reconhecidas": desconhecidas,
    }


def refinar_mensagem(rascunho, tom="sereno"):
    analise = analisar_texto(rascunho)
    base = analise["corrigido"].strip()
    if not base:
        return {"status": "vazio", "texto": "", "analise": analise}

    if base[-1] not in ".!?":
        base += "."
    base = base[0].upper() + base[1:]

    tom_n = norm(tom)
    if tom_n in ("direto", "curto", "objetivo"):
        final = base
    elif tom_n in ("fraterno", "acolhedor", "cuidado"):
        final = f"Olá! Passando com carinho para compartilhar: {base} Qualquer coisa que precisar, estou por aqui."
    else:
        final = f"{base} Que possamos seguir com clareza, paz e atenção no dia a dia."

    return {
        "status": "refinado",
        "tom": tom_n or "sereno",
        "texto": final,
        "analise": analise,
    }


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "corrigir"
    texto = " ".join(sys.argv[2:]).strip() if len(sys.argv) > 2 else "oracao e vigilia nos ultimos dias"
    if modo == "refinar":
        print(json.dumps(refinar_mensagem(texto, tom="sereno"), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(analisar_texto(texto), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
