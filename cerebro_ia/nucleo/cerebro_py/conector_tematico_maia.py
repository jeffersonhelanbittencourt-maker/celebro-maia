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


def conectar_tema(tema_consulta, max_por_bloco=2):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "conexoes": []}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "conexoes": []}

    t_norm = _normalizar(tema_consulta)
    palavras = [p for p in t_norm.split(" ") if len(p) >= 3]

    por_categoria = {
        "escrituras": [],
        "liahona": [],
        "ultimos_dias": [],
        "outros": [],
    }

    pontuados = []
    for item in dados:
        if not isinstance(item, dict):
            continue
        area_norm = _normalizar(item.get("area", ""))
        blob = _normalizar(
            f"{item.get('tema', '')} {item.get('referencia', '')} "
            f"{item.get('resumo_escritura', '')} {item.get('valor_principio', '')} "
            f"{item.get('ultimos_dias', '')} {item.get('area', '')}"
        )
        score = sum(1 for p in palavras if p in blob)
        if t_norm and t_norm in blob:
            score += 4
        if score > 0:
            pontuados.append((score, area_norm, item))

    pontuados.sort(key=lambda x: x[0], reverse=True)

    for _, area_norm, item in pontuados:
        if any(k in area_norm for k in ("biblia", "mormon", "convenios", "perola", "escritura", "obras")):
            destino = "escrituras"
        elif "liahona" in area_norm:
            destino = "liahona"
        elif "ultimos dias" in area_norm or "preparo" in area_norm:
            destino = "ultimos_dias"
        else:
            destino = "outros"

        if len(por_categoria[destino]) < max_por_bloco:
            por_categoria[destino].append(
                {
                    "id": item.get("id", ""),
                    "area": item.get("area", ""),
                    "tema": item.get("tema", ""),
                    "referencia": item.get("referencia", ""),
                    "principio": item.get("valor_principio", ""),
                    "ultimos_dias": item.get("ultimos_dias", ""),
                }
            )

    linhas_sintese = [f"Conexão temática para: {tema_consulta}"]
    for chave, rotulo in [
        ("escrituras", "Escrituras"),
        ("liahona", "A Liahona"),
        ("ultimos_dias", "Últimos Dias"),
        ("outros", "Acervo Geral"),
    ]:
        itens = por_categoria[chave]
        if itens:
            linhas_sintese.append(f"\n[{rotulo}]")
            for it in itens:
                linhas_sintese.append(
                    f"- {it['tema']} ({it['referencia']}): {it['principio']}"
                )

    return {
        "status": "conexao_concluida",
        "tema": tema_consulta,
        "sintese": "\n".join(linhas_sintese),
        "por_categoria": por_categoria,
    }


def main():
    tema = " ".join(sys.argv[1:]).strip() or "fé, paz e preparo nos últimos dias"
    print(json.dumps(conectar_tema(tema), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
