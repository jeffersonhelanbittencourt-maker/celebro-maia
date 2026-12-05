import json
import os
import sys
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")

EIXOS_SITE = {
    "Conferência Geral": ["conferencia", "discurso", "profeta", "apostolo"],
    "Escrituras e Guias": ["mormon", "convenios", "perola", "testamento", "guia", "dicionario"],
    "A Liahona e Revistas": ["liahona", "jovens", "amigo", "revista"],
    "Vem, e Segue-Me e Lar": ["segue-me", "familia", "lar", "principios"],
    "Templo e História": ["templo", "historia", "santos", "geracoes"],
    "Últimos Dias e Preparo": ["ultimos dias", "preparo", "coligacao", "resiliencia"],
}


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def auditar_lacunas():
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada"}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido"}

    contagem_eixos = {k: 0 for k in EIXOS_SITE}
    for item in dados:
        if not isinstance(item, dict):
            continue
        blob = _normalizar(
            f"{item.get('id', '')} {item.get('area', '')} {item.get('tema', '')} "
            f"{item.get('referencia', '')} {item.get('ultimos_dias', '')}"
        )
        for eixo, palavras in EIXOS_SITE.items():
            if any(_normalizar(p) in blob for p in palavras):
                contagem_eixos[eixo] += 1

    lacunas = [eixo for eixo, qtd in contagem_eixos.items() if qtd == 0]
    pouco_cobertos = [eixo for eixo, qtd in contagem_eixos.items() if 0 < qtd <= 2]

    return {
        "status": "auditoria_concluida",
        "total_registros_base": len(dados),
        "cobertura_por_eixo": contagem_eixos,
        "eixos_sem_nenhum_registro": lacunas,
        "eixos_com_pouca_cobertura": pouco_cobertos,
    }


def main():
    print(json.dumps(auditar_lacunas(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
