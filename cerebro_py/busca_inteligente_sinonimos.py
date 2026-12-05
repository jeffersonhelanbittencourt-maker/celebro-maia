import json
import os
import sys
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")

SINONIMOS = {
    "fe": ["fe", "crenca", "confianca", "esperanca", "testemunho", "firmeza"],
    "oracao": ["oracao", "prece", "suplica", "pedir", "revelacao", "escuta"],
    "paz": ["paz", "calma", "serenidade", "tranquilidade", "consolo", "alicerce"],
    "ultimos dias": ["ultimos dias", "preparo", "preparacao", "coligacao", "sinais", "vigiar"],
    "familia": ["familia", "lar", "pais", "filhos", "uniao", "geracoes"],
    "liahona": ["liahona", "revista", "bussola", "mensagem", "conferencia"],
    "servico": ["servico", "ajuda", "caridade", "amor", "ministrar", "bondade"],
    "arrependimento": ["arrependimento", "perdao", "mudanca", "recomeco", "humildade"],
}


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def expandir_termos(consulta):
    c_norm = _normalizar(consulta)
    base_palavras = [p for p in c_norm.split(" ") if len(p) >= 2]
    expandidos = set(base_palavras)
    if c_norm:
        expandidos.add(c_norm)

    for chave, lista in SINONIMOS.items():
        chave_norm = _normalizar(chave)
        if chave_norm in c_norm or any(p in [_normalizar(x) for x in lista] for p in base_palavras):
            expandidos.add(chave_norm)
            for s in lista:
                expandidos.add(_normalizar(s))

    return sorted(expandidos)


def buscar_inteligente(consulta, limite=8):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "resultados": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "resultados": []}

    termos = expandir_termos(consulta)
    c_norm = _normalizar(consulta)
    ranqueados = []

    for item in dados:
        if not isinstance(item, dict):
            continue
        blob = _normalizar(
            f"{item.get('id', '')} {item.get('area', '')} {item.get('tema', '')} "
            f"{item.get('referencia', '')} {item.get('resumo_escritura', '')} "
            f"{item.get('valor_principio', '')} {item.get('ultimos_dias', '')}"
        )
        score = 0
        termos_batidos = []
        for t in termos:
            if t and t in blob:
                score += 2 if len(t) >= 4 else 1
                termos_batidos.append(t)
        if c_norm and c_norm in blob:
            score += 5

        if score > 0:
            ranqueados.append((score, termos_batidos, item))

    ranqueados.sort(key=lambda x: x[0], reverse=True)
    selecionados = []
    for sc, tb, it in ranqueados[: max(1, int(limite))]:
        selecionados.append(
            {
                "score": sc,
                "id": it.get("id", ""),
                "area": it.get("area", ""),
                "tema": it.get("tema", ""),
                "referencia": it.get("referencia", ""),
                "principio": it.get("valor_principio", ""),
                "termos_conectados": tb[:6],
            }
        )

    return {
        "status": "busca_concluida",
        "consulta_original": consulta,
        "termos_expandidos": termos[:15],
        "total_encontrados": len(ranqueados),
        "resultados": selecionados,
    }


def main():
    consulta = " ".join(sys.argv[1:]).strip() or "paz e preparo nos ultimos dias"
    print(json.dumps(buscar_inteligente(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
