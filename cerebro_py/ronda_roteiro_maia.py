import json
import os
import sys
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def gerar_ponto_ronda(foco=""):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "texto": ""}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "texto": ""}

    itens_ronda = []
    for it in dados:
        if not isinstance(it, dict):
            continue
        blob = _normalizar(f"{it.get('area', '')} {it.get('tema', '')} {it.get('id', '')}")
        if "ronda" in blob:
            itens_ronda.append(it)

    if not itens_ronda:
        return {
            "status": "sem_itens_ronda",
            "texto": "Nenhum registro separado da Ronda encontrado na base_cerebro.json.",
        }

    foco_n = _normalizar(foco)
    escolhido = itens_ronda[0]
    if foco_n:
        palavras = [p for p in foco_n.split() if len(p) >= 2]
        melhor_score = -1
        for it in itens_ronda:
            texto_it = _normalizar(
                f"{it.get('tema', '')} {it.get('resumo_escritura', '')} "
                f"{it.get('valor_principio', '')} {it.get('ultimos_dias', '')}"
            )
            score = sum(1 for p in palavras if p in texto_it)
            if score > melhor_score:
                melhor_score = score
                escolhido = it

    linhas = [
        "PONTO SEPARADO — RONDA (MAIA)",
        "=" * 36,
        f"Tema: {escolhido.get('tema', 'Ronda')}",
        f"Referência: {escolhido.get('referencia', '')}",
        "",
        "O que observar / princípio:",
        f"  {escolhido.get('valor_principio') or escolhido.get('resumo_escritura') or ''}",
        "",
        "Leitura nos últimos dias:",
        f"  {escolhido.get('ultimos_dias') or ''}",
        "",
        "Passo prático:",
        "  Manter atenção serena, escuta real e um gesto simples de cuidado ou acompanhamento.",
    ]

    return {
        "status": "ponto_ronda_gerado",
        "tema": escolhido.get("tema", ""),
        "texto": "\n".join(linhas),
    }


def main():
    foco = " ".join(sys.argv[1:]).strip()
    res = gerar_ponto_ronda(foco)
    print(res.get("texto", json.dumps(res, ensure_ascii=False, indent=2)))


if __name__ == "__main__":
    main()
