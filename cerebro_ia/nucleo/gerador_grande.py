import json
import os
import sqlite3

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
JSON_P = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")
DB_P = os.path.join(RAIZ, "cerebro_ia", "dados", "cerebro.db")
EMB_P = os.path.join(RAIZ, "app_web", "base_embutida.js")

ITENS = [
    ("fe_01", "Doutrina", "Fé em Jesus Cristo", "Alma 32:21", "A fé leva à ação confiante em Cristo.", "Confiar no Salvador no dia a dia.", "Fé firme traz paz nos últimos dias."),
    ("oracao_01", "Adoração", "Oração Sincera", "Enos 1:4", "Falar com Deus com humildade e gratidão.", "Manter diálogo constante com o Pai.", "A oração fortalece o espírito em tempos difíceis."),
    ("lar_01", "Família", "Paz no Lar", "Mosias 4:14", "Cultivar paciência, respeito e amor em casa.", "Fazer do lar um lugar de paz.", "Lares firmes ajudam a atravessar os últimos dias."),
    ("convenio_01", "Templo", "Convênios e Fidelidade", "D&C 25:13", "Honrar as promessas feitas ao Senhor.", "Viver com lealdade aos convênios.", "Os convênios dão direção segura."),
    ("servico_01", "Comunidade", "Serviço e Ministração", "Mosias 2:17", "Ajudar ao próximo com simplicidade.", "Perceber necessidades ao redor.", "Servir une as pessoas com amor."),
    ("ronda_01", "Ronda", "Ronda: Atenção e Calma", "Bloco Ronda", "Observar o ambiente com calma e atenção.", "Agir com prudência e serenidade.", "Atenção diária previne transtornos."),
    ("ronda_02", "Ronda", "Ronda: Respeito e Cuidado", "Bloco Ronda", "Tratar todos com educação e clareza.", "Manter ordem e apoio prático.", "Comportamento sereno traz segurança."),
]


def carregar_json():
    if not os.path.isfile(JSON_P):
        return []
    try:
        with open(JSON_P, "r", encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, list) else []
    except Exception:
        return []


def salvar_sqlite(base):
    if not os.path.isfile(DB_P):
        return
    conn = sqlite3.connect(DB_P)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS memorias ("
        "id TEXT PRIMARY KEY, area TEXT, tema TEXT, referencia TEXT, "
        "resumo_escritura TEXT, valor_principio TEXT, ultimos_dias TEXT)"
    )
    info = cur.execute("PRAGMA table_info(memorias)").fetchall()
    colunas = [linha[1] for linha in info] if info else []
    if not colunas:
        conn.close()
        return

    placeholders = ", ".join("?" for _ in colunas)
    col_sql = ", ".join(colunas)

    for item in base:
        if not isinstance(item, dict):
            continue
        valores = tuple(str(item.get(col, "")) for col in colunas)
        cur.execute(
            f"INSERT OR REPLACE INTO memorias ({col_sql}) VALUES ({placeholders})",
            valores,
        )

    conn.commit()
    conn.close()


def main():
    base = carregar_json()
    ids_vistos = {x.get("id") for x in base if isinstance(x, dict) and x.get("id")}
    adicionados = 0

    for cid, area, tema, ref, resumo, princ, ud in ITENS:
        if cid not in ids_vistos:
            base.append({
                "id": cid,
                "area": area,
                "tema": tema,
                "referencia": ref,
                "resumo_escritura": resumo,
                "valor_principio": princ,
                "ultimos_dias": ud,
            })
            ids_vistos.add(cid)
            adicionados += 1

    os.makedirs(os.path.dirname(JSON_P), exist_ok=True)
    with open(JSON_P, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, indent=2)

    os.makedirs(os.path.dirname(EMB_P), exist_ok=True)
    with open(EMB_P, "w", encoding="utf-8") as f:
        f.write("window.MAIA_BASE_EMBUTIDA = " + json.dumps(base, ensure_ascii=False) + ";\n")

    salvar_sqlite(base)
    print(f"Pronto! +{adicionados} novos itens | Total na base: {len(base)}")


if __name__ == "__main__":
    main()
