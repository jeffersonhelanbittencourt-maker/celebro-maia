import json
import os
import sqlite3

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
JSON_PATH = os.path.join(RAIZ, "cerebro_ia", "dados", "base_cerebro.json")
DB_PATH = os.path.join(RAIZ, "cerebro_ia", "dados", "cerebro.db")
EMBUTIDA_PATH = os.path.join(RAIZ, "app_web", "base_embutida.js")

REGRAS_DE_FE = [
    ("1ª Regra de Fé", "Deus, o Pai Eterno, e Seu Filho Jesus Cristo e o Espírito Santo", "Fé na Trindade e na unidade divina que guia a revelação."),
    ("2ª Regra de Fé", "Os homens serão punidos por seus próprios pecados e não pela transgressão de Adão", "Responsabilidade pessoal, livre-arbítrio e escolha moral."),
    ("3ª Regra de Fé", "Pela Expiação de Cristo, toda a humanidade pode ser salva pela obediência às leis e ordenanças", "Confiança na graça de Cristo e nos convênios."),
    ("4ª Regra de Fé", "Primeiros princípios e ordenanças do evangelho: Fé, Arrependimento, Batismo e Imposição de Mãos", "Caminho seguro de discipulado cristão."),
    ("5ª Regra de Fé", "Chamado de homens para pregar o evangelho e administrar ordenanças por profecia e imposição de mãos", "Autoridade legítima do sacerdócio."),
    ("6ª Regra de Fé", "A mesma organização que existiu na Igreja primitiva: apóstolos, profetas, pastores, mestres e evangelistas", "Ordem inspirada da Igreja restaurada."),
    ("7ª Regra de Fé", "Dom de línguas, profecia, revelação, visões, cura e interpretação de línguas", "Manifestações do Espírito para edificar."),
    ("8ª Regra de Fé", "Cremos que a Bíblia é a palavra de Deus na medida em que está traduzida corretamente; e o Livro de Mórmon", "Harmonia entre escrituras antigas e modernas."),
    ("9ª Regra de Fé", "Cremos em tudo o que Deus revelou, tudo o que Ele revela agora e em muitas coisas grandiosas e importantes que Ele ainda revelará", "Revelação contínua e mente aberta à verdade."),
    ("10ª Regra de Fé", "Coligação literal de Israel e restauração das Dez Tribos; Sião edificada neste continente; Terra renovada e reinado de Cristo", "Esperança na coligação e na paz milenar."),
    ("11ª Regra de Fé", "Reivindicamos o privilégio de adorar a Deus Todo-Poderoso de acordo com os ditames da própria consciência", "Liberdade religiosa, respeito e consciência limpa."),
    ("12ª Regra de Fé", "Cremos na submissão a reis, presidentes, governantes e magistrados, obedecendo, honrando e sustentando a lei", "Boa cidadania, ordem e respeito às leis justas."),
    ("13ª Regra de Fé", "Ser honestos, verdadeiros, castos, benevolentes, virtuosos e fazer o bem a todos os homens", "Caráter cristão no trabalho, na rua e no lar."),
]

LIVROS_ESTUDO = [
    ("1 Néfi", "Fé na voz do Senhor, deixar o supérfluo e seguir o caminho estreito com perseverança."),
    ("2 Néfi", "A doutrina de Cristo, o propósito da queda de Adão e Eva e a alegria de sermos felizes."),
    ("Jacó", "Cuidado espiritual, pureza de coração, perdão e a alegoria da oliveira."),
    ("Enos", "Oração fervorosa que se estende até a noite e remissão dos pecados pela fé em Cristo."),
    ("Mosias", "Tornar-se como criança submissa, servir ao próximo e entrar no rebanho de Deus."),
    ("Alma", "Nascer de Deus, vencer provações com fé, justiça e misericórdia."),
    ("Helamã", "Construir o alicerce sobre a rocha de Jesus Cristo para resistir às tempestades."),
    ("3 Néfi", "O ministério do Cristo ressuscitado entre os nefitas, oração, unidade e amor."),
    ("Éter", "Fé que move montanhas, humildade diante do Senhor e esperança inabalável."),
    ("Morôni", "Caridade que nunca falha, dons do Espírito e o testemunho por meio do Espírito Santo."),
]

EIXOS_APLICACAO = [
    ("no Lar e na Família", "Fortalecer a unidade familiar, o diálogo paciente e o ambiente de paz em casa."),
    ("na Rotina Diária", "Transformar escolhas simples do dia a dia em testemunho vivo de discipulado."),
    ("nos Convênios e Templo", "Lembrar das promessas sagradas e buscar força espiritual na Casa do Senhor."),
    ("nos Últimos Dias", "Manter vigilância serena, esperança firme em Cristo e preparo espiritual constante."),
]

TEMAS_RONDA_EXPANDIDOS = [
    ("Ronda: Leitura de Ambiente e Prevenção", "Observar sinais no entorno com calma, bom senso e atenção aos detalhes."),
    ("Ronda: Comunicação Calma e Respeitosa", "Falar com clareza, firmeza serena e educação em qualquer abordagem."),
    ("Ronda: Cuidado com Pessoas em Vulnerabilidade", "Perceber quem precisa de acolhimento, orientação ou apoio imediato."),
    ("Ronda: Ordem, Segurança e Registro", "Manter o registro objetivo do que foi observado e agir dentro das normas."),
]


def gerar_pacote_expandido():
    itens = []
    for idx, (titulo, resumo, foco) in enumerate(REGRAS_DE_FE, 1):
        for idx_eixo, (eixo_nome, eixo_texto) in enumerate(EIXOS_APLICACAO[:2], 1):
            sufixo_id = f"eixo{idx_eixo}"
            slug = f"regra_{idx:02d}_{sufixo_id}"
            itens.append({
                "id": slug,
                "area": "Regras de Fé",
                "tema": f"{titulo} — {eixo_nome.capitalize()}",
                "referencia": f"Regras de Fé 1:{idx}",
                "resumo_escritura": resumo,
                "valor_principio": f"{foco} {eixo_texto}",
                "ultimos_dias": "Manter princípios firmes e claros em tempos de mudança rápida.",
            })

    for idx, (livro, resumo_livro) in enumerate(LIVROS_ESTUDO, 1):
        for eixo_nome, eixo_texto in EIXOS_APLICACAO:
            slug = f"lm_{idx:02d}_{eixo_nome.split()[0].lower()}"
            itens.append({
                "id": slug,
                "area": "Livro de Mórmon",
                "tema": f"{livro} — {eixo_nome.capitalize()}",
                "referencia": f"Livro de Mórmon ({livro})",
                "resumo_escritura": resumo_livro,
                "valor_principio": f"Aplicar os ensinamentos de {livro}: {eixo_texto}",
                "ultimos_dias": "O Livro de Mórmon fortalece a testemunha de Cristo nos últimos dias.",
            })

    for idx, (titulo_ronda, desc_ronda) in enumerate(TEMAS_RONDA_EXPANDIDOS, 1):
        itens.append({
            "id": f"ronda_exp_{idx:02d}",
            "area": "Ronda",
            "tema": titulo_ronda,
            "referencia": "Bloco Ronda — Operação e Cuidado",
            "resumo_escritura": desc_ronda,
            "valor_principio": f"{desc_ronda} Agir sempre com equilíbrio e serenidade.",
            "ultimos_dias": "Atenção e preparo reduzem riscos na rotina diária.",
        })

    return itens


def aplicar_expansao():
    base = []
    if os.path.isfile(JSON_PATH):
        try:
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, list):
                base = d
        except Exception:
            base = []

    ids_existentes = {x.get("id") for x in base if isinstance(x, dict) and x.get("id")}
    novos = gerar_pacote_expandido()
    adicionados = 0

    for item in novos:
        if item["id"] not in ids_existentes:
            base.append(item)
            ids_existentes.add(item["id"])
            adicionados += 1

    os.makedirs(os.path.dirname(JSON_PATH), exist_ok=True)
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, indent=2)

    with open(EMBUTIDA_PATH, "w", encoding="utf-8") as f:
        f.write("window.MAIA_BASE_EMBUTIDA = " + json.dumps(base, ensure_ascii=False) + ";\n")

    if os.path.isfile(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS memorias ("
            "id TEXT PRIMARY KEY, area TEXT, tema TEXT, referencia TEXT, "
            "resumo_escritura TEXT, valor_principio TEXT, ultimos_dias TEXT)"
        )
        for it in base:
            cur.execute(
                "INSERT OR REPLACE INTO memorias "
                "(id, area, tema, referencia, resumo_escritura, valor_principio, ultimos_dias) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    it.get("id", ""),
                    it.get("area", ""),
                    it.get("tema", ""),
                    it.get("referencia", ""),
                    it.get("resumo_escritura", ""),
                    it.get("valor_principio", ""),
                    it.get("ultimos_dias", ""),
                ),
            )
        conn.commit()
        conn.close()

    return adicionados, len(base)


if __name__ == "__main__":
    add, total = aplicar_expansao()
    print(f"Expansão concluída: +{add} novos registros | Total no acervo: {total}")
