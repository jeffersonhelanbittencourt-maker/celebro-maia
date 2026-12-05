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


def pensar_profundo(tema_ou_duvida, max_itens=5):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "pensamento": ""}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list) or not dados:
        return {"status": "sem_registros", "pensamento": ""}

    q_norm = _normalizar(tema_ou_duvida)
    palavras = [p for p in q_norm.split(" ") if len(p) >= 3]
    ranqueados = []

    for item in dados:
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
        ranqueados.append((score, item))

    ranqueados.sort(key=lambda x: x[0], reverse=True)
    escolhidos = [it for sc, it in ranqueados if sc > 0][:max_itens]
    if not escolhidos:
        escolhidos = [it for _, it in ranqueados[:max_itens]]

    ids = [it.get("id", "") for it in escolhidos]
    areas = sorted({it.get("area", "") for it in escolhidos if it.get("area")})
    refs = [it.get("referencia", "") for it in escolhidos if it.get("referencia")]
    principios = [it.get("valor_principio", "") for it in escolhidos if it.get("valor_principio")]
    cenario_ud = [it.get("ultimos_dias", "") for it in escolhidos if it.get("ultimos_dias")]

    texto_pensado = (
        f"RACIOCÍNIO PROFUNDO DO CÉREBRO MAIA\n"
        f"Tema em análise: {tema_ou_duvida}\n"
        f"Áreas cruzadas: {', '.join(areas)}\n\n"
        f"[1. Tese e Princípio Central]\n"
        f"{' '.join(principios[:2])}\n\n"
        f"[2. Cruzamento entre Escrituras, Livros e A Liahona]\n"
        f"Ao confrontar as passagens ({'; '.join(refs[:3])}), o fio condutor mostra que a verdade "
        f"se torna operante quando passa da leitura intelectual para a obediência prática e o exame sincero.\n\n"
        f"[3. Leitura para os Últimos Dias]\n"
        f"{' '.join(cenario_ud[:2])}\n\n"
        f"[4. Perguntas para Aprofundar o Estudo]\n"
        f"- Qual princípio deste tema precisa ser praticado hoje com mais constância?\n"
        f"- Como esse ensino protege contra distrações e enganos nos últimos dias?\n"
        f"- Que escritura ou mensagem da Liahona aprofunda esse ponto para ensino ou conversa?"
    )

    return {
        "status": "pensamento_concluido",
        "consulta": tema_ou_duvida,
        "registros_conectados": ids,
        "pensamento": texto_pensado,
    }


def main():
    consulta = " ".join(sys.argv[1:]).strip() or "livros liahona e preparo nos ultimos dias"
    print(json.dumps(pensar_profundo(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
