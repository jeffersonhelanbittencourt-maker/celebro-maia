import json
import re
import sys
import unicodedata


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def _sentencas(texto):
    limpo = re.sub(r"\s+", " ", str(texto or "")).strip()
    partes = [s.strip() for s in re.split(r"(?<=[.!?])\s+", limpo) if s.strip()]
    return partes or ([limpo] if limpo else [])


def formatar_estilo(texto, estilo="corrido"):
    est = _normalizar(estilo)
    sents = _sentencas(texto)
    if not sents:
        return "Sem conteúdo para formatar."

    if est in ("topicos", "lista", "pontos", "estudo"):
        linhas = ["Pontos principais:"]
        for s in sents:
            linhas.append(f"- {s}")
        return "\n".join(linhas
d ~/projetos/maia-cerebro-hibrido && \
cat << 'EOF' > cerebro_py/corretor_palavras_maia.py
import difflib
import json
import os
import re
import sys
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")

VOCABULARIO_BASE = [
    "oracao", "fe", "arrependimento", "perdao", "paz", "esperanca", "caridade",
    "servico", "familia", "lar", "convenios", "bencaos", "revelacao", "espirito",
    "profetas", "escrituras", "biblia", "mormon", "convenios", "perola",
    "liahona", "ultimos", "dias", "preparo", "preparacao", "discernimento",
    "humildade", "paciencia", "constancia", "testemunho", "amor", "compaixao",
    "mensagem", "reuniao", "estudo", "convite", "visita", "ministracao",
    "igreja", "conselho", "ajuda", "alegria", "consolo", "firmeza",
]


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9\s]+", " ", texto).strip()


def _construir_vocabulario():
    vocab = set(VOCABULARIO_BASE)
    if os.path.isfile(BASE_JSON_PATH):
        try:
            with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
                dados = json.load(f)
            if isinstance(dados, list):
                for item in dados[:600]:
                    if not isinstance(item, dict):
                        continue
                    trecho = f"{item.get('tema', '')} {item.get('area', '')} {item.get('valor_principio', '')}"
                    for tok in _normalizar(trecho).split():
                        if len(tok) >= 3:
                            vocab.add(tok)
        except Exception:
            pass
    return sorted(vocab)


def analisar_palavra(palavra_bruta, vocabulario=None):
    if vocabulario is None:
        vocabulario = _construir_vocabulario()

    original = str(palavra_bruta or "").strip()
    norm = _normalizar(original)

    if not norm:
        return {
            "entrada": original,
            "status": "vazio",
            "mensagem": "Você não digitou nenhuma palavra — qual palavra você queria escrever?",
        }

    if norm in vocabulario:
        return {
            "entrada": original,
            "normalizada": norm,
            "status": "correta",
            "sugestao": norm,
            "mensagem": f"Palavra reconhecida certinha: '{norm}'.",
        }

    # Busca por similaridade de caracteres e início parecido
    matches = difflib.get_close_matches(norm, vocabulario, n=4, cutoff=0.58)
    if not matches:
        # Tenta cortar de 58 para 45% em palavras curtas ou muito alteradas
        matches = difflib.get_close_matches(norm, vocabulario, n=3, cutoff=0.45)

    # Prioriza palavras que compartilham a primeira letra se houver empate
    if matches:
        matches.sort(key=lambda w: (0 if w[0] == norm[0] else 1, -difflib.SequenceMatcher(None, norm, w).ratio()))
        melhor = matches[0]
        ratio = difflib.SequenceMatcher(None, norm, melhor).ratio()
        if ratio >= 0.52:
            return {
                "entrada": original,
                "normalizada": norm,
                "status": "corrigida_com_certeza",
                "sugestao": melhor,
                "alternativas": matches[:3],
                "confianca": round(ratio, 2),
                "mensagem": f"Você digitou '{original}' — acho que a palavra certa é '{melhor}' (outras opções: {', '.join(matches[:3])}).",
            }

        return {
            "entrada": original,
            "normalizada": norm,
            "status": "palpite_incerto",
            "sugestao": melhor,
            "alternativas": matches[:3],
            "confianca": round(ratio, 2),
            "mensagem": (
                f"Você digitou '{original}'. Meu palpite mais próximo é '{melhor}', "
                f"mas não tenho certeza — qual palavra você realmente quis dizer ali?"
            ),
        }

    return {
        "entrada": original,
        "normalizada": norm,
        "status": "nao_entendida",
        "sugestao": None,
        "alternativas": [],
        "mensagem": (
            f"Opa, '{original}' ficou bem diferente do que eu reconheço aqui. "
            f"Qual era a palavra certa que você digitou ali?"
        ),
    }


def analisar_frase(frase):
    partes = [p for p in str(frase or "").split() if p.strip()]
    vocab = _construir_vocabulario()
    analises = [analisar_palavra(p, vocab) for p in partes]
    duvidas = [a for a in analises if a.get("status") in ("nao_entendida", "palpite_incerto")]
    corrigidas = [a for a in analises if a.get("status") == "corrigida_com_certeza"]

    frase_reconstruida = " ".join(
        (a.get("sugestao") or a.get("entrada") or "") for a in analises
    ).strip()

    aviso = ""
    if duvidas:
        palavras_duvida = ", ".join(f"'{d['entrada']}'" for d in duvidas)
        aviso = f"Atenção: não deu para ter certeza em {palavras_duvida} — qual palavra seria ali?"

    return {
        "frase_original": frase,
        "frase_sugerida": frase_reconstruida,
        "corrigidas": corrigidas,
        "duvidas": duvidas,
        "aviso": aviso,
    }


def main():
    texto = " ".join(sys.argv[1:]).strip()
    if not texto:
        print('Uso: python cerebro_py/corretor_palavras_maia.py "palavra ou frase aqui"')
        return
    if len(texto.split()) == 1:
        print(json.dumps(analisar_palavra(texto), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(analisar_frase(texto), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
