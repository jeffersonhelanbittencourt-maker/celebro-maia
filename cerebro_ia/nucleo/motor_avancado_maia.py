import json
import math
import os
import re
import sqlite3
import sys
import unicodedata

from corretor_e_refinador import analisar_texto

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CEREBRO_DIR = os.path.join(RAIZ, "cerebro_ia")
BASE_JSON = os.path.join(CEREBRO_DIR, "dados", "base_cerebro.json")
DB_PATH = os.path.join(CEREBRO_DIR, "dados", "cerebro.db")

SINONIMOS = {
    "fe": ["confianca", "crenca", "firmeza", "testemunho"],
    "paz": ["calma", "serenidade", "tranquilidade", "consolo"],
    "oracao": ["orar", "suplica", "falar com deus", "comunicacao"],
    "convenio": ["promessa", "alianca", "compromisso", "templo"],
    "ronda": ["vigilancia", "atencao", "cuidado", "observacao", "escuta"],
    "ultimos": ["futuro", "sinais", "preparo", "preparacao", "fim"],
    "hino": ["musica", "cantico", "louvor", "jovens", "criancas"],
    "familia": ["lar", "casa", "pais", "filhos", "unidade"],
}


def norm(txt):
    t = unicodedata.normalize("NFD", str(txt or "").lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return " ".join(t.split())


def expandir_termos(consulta):
    n = norm(consulta)
    base_tokens = [p for p in re.findall(r"[a-z0-9]{2,}", n)]
    expandidos = set(base_tokens)
    for tok in base_tokens:
        for chave, lista in SINONIMOS.items():
            if tok == chave or tok in lista:
                expandidos.add(chave)
                expandidos.update(lista)
    return base_tokens, sorted(expandidos)


def carregar_itens():
    itens = []
    if os.path.isfile(BASE_JSON):
        try:
            with open(BASE_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                itens = [x for x in data if isinstance(x, dict)]
        except Exception:
            itens = []

    if not itens and os.path.isfile(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tabelas = [r[0] for r in cur.fetchall()]
            if "conhecimento" in tabelas:
                cur.execute("SELECT id, area, tema, referencia, resumo_escritura, valor_principio, ultimos_dias FROM conhecimento")
                for row in cur.fetchall():
                    itens.append({
                        "id": row[0],
                        "area": row[1],
                        "tema": row[2],
                        "referencia": row[3],
                        "resumo_escritura": row[4],
                        "valor_principio": row[5],
                        "ultimos_dias": row[6],
                    })
            conn.close()
        except Exception:
            pass
    return itens


def buscar_ranqueado(consulta, limite=5, excluir_ronda=False):
    itens = carregar_itens()
    if not itens:
        return []

    diretos, expandidos = expandir_termos(consulta)
    if not expandidos:
        return itens[:limite]

    docs = []
    df = {t: 0 for t in expandidos}
    for it in itens:
        blob = norm(
            f"{it.get('id', '')} {it.get('area', '')} {it.get('tema', '')} "
            f"{it.get('referencia', '')} {it.get('resumo_escritura', '')} "
            f"{it.get('valor_principio', '')} {it.get('ultimos_dias', '')}"
        )
        if excluir_ronda and "ronda" in norm(f"{it.get('area', '')} {it.get('id', '')}"):
            continue
        docs.append((it, blob))
        for t in expandidos:
            if t in blob:
                df[t] += 1

    total_docs = max(len(docs), 1)
    ranqueados = []
    for it, blob in docs:
        score = 0.0
        for t in expandidos:
            freq = len(re.findall(r"\b" + re.escape(t) + r"\b", blob))
            if freq > 0:
                idf = math.log((1.0 + total_docs) / (1.0 + df.get(t, 0))) + 1.0
                peso = 2.2 if t in diretos else 1.0
                score += (1.0 + math.log(1.0 + freq)) * idf * peso
        if norm(consulta) and norm(consulta) in blob:
            score += 4.5
        if score > 0:
            ranqueados.append((score, it))

    ranqueados.sort(key=lambda x: x[0], reverse=True)
    return [it for _, it in ranqueados[:limite]]


def compor_resposta_avancada(consulta, modo="normal", limite=3):
    analise = analisar_texto(consulta)
    consulta_efetiva = analise["corrigido"] or consulta
    itens = buscar_ranqueado(consulta_efetiva, limite=limite, excluir_ronda=False)

    if not itens:
        return {
            "consulta_original": consulta,
            "consulta_corrigida": consulta_efetiva,
            "analise_palavras": analise,
            "itens_encontrados": 0,
            "texto": (
                f"Tema: {consulta_efetiva}\n"
                "Ainda não há itens carregados no base_cerebro.json para este recorte. "
                "Use o importador de arquivos externos ou adicione registros à base."
            ),
        }

    blocos = []
    for idx, it in enumerate(itens, 1):
        area = it.get("area") or "Acervo"
        tema = it.get("tema") or "Registro"
        ref = it.get("referencia") or ""
        resumo = it.get("resumo_escritura") or ""
        principio = it.get("valor_principio") or ""
        ultimos = it.get("ultimos_dias") or ""

        if modo == "curto":
            bloco = f"{idx}. [{area}] {tema} ({ref}) — {principio or resumo}"
        elif modo == "expandido":
            bloco = (
                f"{idx}. [{area}] {tema} ({ref})\n"
                f"   • Leitura / Escritura: {resumo}\n"
                f"   • Princípio central: {principio}\n"
                f"   • Conexão com os últimos dias: {ultimos}\n"
                f"   • Aplicação prática: escolher uma ação concreta hoje e manter constância."
            )
        else:
            bloco = (
                f"{idx}. [{area}] {tema} ({ref})\n"
                f"   • Princípio: {principio or resumo}\n"
                f"   • Últimos dias: {ultimos}"
            )
        blocos.append(bloco.strip())

    cabecalho = f"MAIA — Síntese sobre: {consulta_efetiva}"
    if consulta_efetiva.lower() != str(consulta).lower():
        cabecalho += f"\n(Ajuste de digitação aplicado a partir de: \"{consulta}\")"

    return {
        "consulta_original": consulta,
        "consulta_corrigida": consulta_efetiva,
        "analise_palavras": analise,
        "itens_encontrados": len(itens),
        "texto": cabecalho + "\n\n" + "\n\n".join(blocos),
    }


def main():
    consulta = " ".join(sys.argv[1:]).strip() if len(sys.argv) > 1 else "fe e preparo nos ultimos dias"
    res = compor_resposta_avancada(consulta, modo="expandido", limite=4)
    print(res["texto"])
    if res["analise_palavras"]["nao_reconhecidas"]:
        print("\nPalavras não reconhecidas:", ", ".join(res["analise_palavras"]["nao_reconhecidas"]))


if __name__ == "__main__":
    main()
