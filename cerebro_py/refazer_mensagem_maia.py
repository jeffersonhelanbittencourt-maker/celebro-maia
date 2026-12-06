import json
import os
import re
import sys
import unicodedata

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from corretor_palavras_maia import analisar_frase  # noqa: E402


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def _limpar_pontuacao(texto):
    limpo = re.sub(r"\s+", " ", str(texto or "")).strip()
    limpo = re.sub(r"\s+([,.!?;:])", r"\1", limpo)
    if limpo and limpo[-1] not in ".!?":
        limpo += "."
    if limpo:
        limpo = limpo[0].upper() + limpo[1:]
    return limpo


def refazer_mensagem(rascunho, contexto="igreja", tom="acolhedor"):
    original = str(rascunho or "").strip()
    if not original:
        return {
            "status": "vazio",
            "mensagem": "Me manda o textinho que você escreveu primeiro que eu refaço e deixo bem redondinho para você.",
        }

    diagnostico = analisar_frase(original)
    base_corrigida = diagnostico.get("frase_sugerida") or original
    frase_limpa = _limpar_pontuacao(base_corrigida)

    ctx_norm = _normalizar(contexto)
    tom_norm = _normalizar(tom)

    if ctx_norm in ("igreja", "ala", "ramo", "ministracao", "chamado"):
        abertura = "Olá! Passando com carinho para compartilhar uma mensagem:"
        fechamento = "Que o Senhor abençoe você e sua família. Se precisar de qualquer coisa, estou à disposição."
    else:
        abertura = "Oi! Passando para deixar esta mensagem bem clara:"
        fechamento = "Qualquer dúvida ou ajuste, me avisa por aqui."

    if tom_norm in ("direto", "curto", "objetivo"):
        corpo = frase_limpa
        texto_final = f"{corpo}"
    elif tom_norm in ("formal", "respeitoso"):
        texto_final = f"Com todo respeito e atenção:\n\n{frase_limpa}\n\n{fechamento}"
    else:
        # acolhedor / padrao
        texto_final = f"{abertura}\n\n{frase_limpa}\n\n{fechamento}"

    return {
        "status": "mensagem_refeita",
        "contexto": contexto,
        "tom": tom,
        "rascunho_original": original,
        "mensagem_pronta": texto_final,
        "palavras_com_duvida": diagnostico.get("duvidas", []),
        "aviso_duvida": diagnostico.get("aviso", ""),
    }


def main():
    if len(sys.argv) < 2:
        print('Uso: python cerebro_py/refazer_mensagem_maia.py "seu textinho aqui" [igreja|geral] [acolhedor|direto|formal]')
        return
    rascunho = sys.argv[1]
    contexto = sys.argv[2] if len(sys.argv) > 2 else "igreja"
    tom = sys.argv[3] if len(sys.argv) > 3 else "acolhedor"
    print(json.dumps(refazer_mensagem(rascunho, contexto, tom), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
