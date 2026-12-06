from collections import Counter
import unicodedata
from motor_avancado_maia import buscar, carregar_base


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def e_ronda(item):
    blob = norm(f"{item.get('area', '')} {item.get('tema', '')} {item.get('id', '')}")
    return "ronda" in blob


def mapear_conexoes(tema, limite=5):
    incluir_ronda = "ronda" in norm(tema)
    itens = buscar(tema, limite=limite, excluir_ronda=not incluir_ronda)
    if not itens:
        base = [x for x in carregar_base() if incluir_ronda or not e_ronda(x)]
        itens = base[:limite]

    areas = Counter()
    temas_ligados = []
    palavras_chave = Counter()
    stop = {"para", "com", "sobre", "como", "mais", "pela", "pelo", "entre", "nos", "nas", "das", "dos", "que", "uma"}

    for it in itens:
        area = (it.get("area") or "Geral").strip()
        titulo = (it.get("tema") or "").strip()
        areas[area] += 1
        if titulo and titulo not in temas_ligados:
            temas_ligados.append(titulo)

        texto_blob = norm(f"{titulo} {it.get('valor_principio', '')} {it.get('ultimos_dias', '')}")
        for tok in texto_blob.split():
            if len(tok) >= 4 and tok not in stop:
                palavras_chave[tok] += 1

    conexoes_conceitos = [p for p, _ in palavras_chave.most_common(6)]
    linhas = [
        f"MAPA DE CONEXÕES — {tema.upper()}",
        "=" * 40,
        f"• Áreas conectadas: {', '.join(f'{a} ({q})' for a, q in areas.most_common(4)) or 'Acervo geral'}",
        f"• Temas relacionados: {', '.join(temas_ligados[:5]) or 'Nenhum tema direto'}",
        f"• Conceitos que mais se cruzam: {', '.join(conexoes_conceitos) or 'fé, paz, preparo'}",
    ]
    return "\n".join(linhas)
