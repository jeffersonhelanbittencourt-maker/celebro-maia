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


def buscar_rapido(termo, limite=5):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "resultados": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "resultados": []}

    termo_norm = _normalizar(termo)
    palavras = [p for p in termo_norm.split(" ") if len(p) >= 2]
    pontuados = []

    for item in dados:
        if not isinstance(item, dict):
            continue
        blob = _normalizar(
            f"{item.get('id', '')} {item.get('tema', '')} {item.get('referencia', '')} "
            f"{item.get('resumo_escritura', '')} {item.get('valor_principio', '')} {item.get('ultimos_dias', '')}"
        )
        if not palavras:
            score = 1
        else:
            score = sum(1 for p in palavras if p in blob)
            if termo_norm and termo_norm in blob:
                score += 3

        if score > 0:
            pontuados.append((score, item))

    pontuados.sort(key=lambda par: par[0], reverse=True)
    selecionados = []
    for score, item in pontuados[: max(1, int(limite))]:
        selecionados.append(
            {
                "score": score,
                "id": item.get("id", ""),
                "tema": item.get("tema", ""),
                "referencia": item.get("referencia", ""),
                "resumo_curto": str(item.get("ultimos_dias", ""))[:140],
            }
        )

    return {
        "status": "ok",
        "termo": termo,
        "total_encontrados": len(pontuados),
        "mostrando": len(selecionados),
        "resultados": selecionados,
    }


def main():
    termo = " ".join(sys.argv[1:]).strip()
    print(json.dumps(buscar_rapido(termo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
