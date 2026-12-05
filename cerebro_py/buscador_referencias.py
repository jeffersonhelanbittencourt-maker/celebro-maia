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


def buscar_por_referencia(trecho_ref):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "resultados": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "resultados": []}

    alvo = _normalizar(trecho_ref)
    encontrados = []

    for item in dados:
        if not isinstance(item, dict):
            continue
        ref_norm = _normalizar(item.get("referencia", ""))
        if not alvo or alvo in ref_norm:
            encontrados.append(
                {
                    "id": item.get("id", ""),
                    "tema": item.get("tema", ""),
                    "referencia": item.get("referencia", ""),
                    "resumo_escritura": item.get("resumo_escritura", ""),
                }
            )

    return {
        "status": "ok",
        "referencia_buscada": trecho_ref,
        "total": len(encontrados),
        "resultados": encontrados,
    }


def main():
    trecho = " ".join(sys.argv[1:]).strip()
    print(json.dumps(buscar_por_referencia(trecho), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
