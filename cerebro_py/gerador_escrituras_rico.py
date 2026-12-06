import json
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMP_DIR = os.path.join(BASE_DIR, "dados", "importacoes")

CATALOGO_REFERENCIAS = [
    ("Bíblia — Velho Testamento", "BIB-VT", "Gênesis 1:1-27", "Criação, ordem e propósito inicial", "https://www.churchofjesuschrist.org/study/scriptures/ot/gen/1?lang=por"),
    ("Bíblia — Velho Testamento", "BIB-VT", "Gênesis 12:1-3", "Chamado, fé e bênçãos de aliança", "https://www.churchofjesuschrist.org/study/scriptures/ot/gen/12?lang=por"),
    ("Bíblia — Velho Testamento", "BIB-VT", "Êxodo 14:13-14", "Ficar firme e ver o livramento de Deus", "https://www.churchofjesuschrist.org/study/scriptures/ot/ex/14?lang=por"),
    ("Bíblia — Velho Testamento", "BIB-VT", "Salmos 23:1-6", "O Senhor como pastor, guia e refúgio", "https://www.churchofjesuschrist.org/study/scriptures/ot/ps/23?lang=por"),
    ("Bíblia — Velho Testamento", "BIB-VT", "Provérbios 3:5-6", "Confiar de todo o coração e endireitar veredas", "https://www.churchofjesuschrist.org/study/scriptures/ot/prov/3?lang=por"),
    ("Bíblia — Velho Testamento", "BIB-VT", "Isaías 41:10", "Não temer, pois Deus fortalece e sustenta", "https://www.churchofjesuschrist.org/study/scriptures/ot/isa/41?lang=por"),
    ("Bíblia — Novo Testamento", "BIB-NT", "Mateus 5:14-16", "Ser luz do mundo com boas obras visíveis", "https://www.churchofjesuschrist.org/study/scriptures/nt/matt/5?lang=por"),
    ("Bíblia — Novo Testamento", "BIB-NT", "Mateus 11:28-30", "Encontrar descanso e alívio em Cristo", "https://www.churchofjesuschrist.org/study/scriptures/nt/matt/11?lang=por"),
    ("Bíblia — Novo Testamento", "BIB-NT", "João 14:27", "Paz que o mundo não consegue dar", "https://www.churchofjesuschrist.org/study/scriptures/nt/john/14?lang=por"),
    ("Bíblia — Novo Testamento", "BIB-NT", "Romanos 8:28", "Todas as coisas cooperam para o bem de quem ama a Deus", "https://www.churchofjesuschrist.org/study/scriptures/nt/rom/8?lang=por"),
    ("Bíblia — Novo Testamento", "BIB-NT", "1 Coríntios 13:4-8", "Caridade paciente, benigna e que nunca falha", "https://www.churchofjesuschrist.org/study/scriptures/nt/1-cor/13?lang=por"),
    ("Bíblia — Novo Testamento", "BIB-NT", "Tiago 1:5-6", "Pedir sabedoria a Deus com fé e sem dúvida", "https://www.churchofjesuschrist.org/study/scriptures/nt/james/1?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "1 Néfi 3:7", "Ir e fazer o que o Senhor ordenou com fé", "https://www.churchofjesuschrist.org/study/scriptures/bofm/1-ne/3?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "2 Néfi 2:25", "Existir para ter alegria no plano de vida", "https://www.churchofjesuschrist.org/study/scriptures/bofm/2-ne/2?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "2 Néfi 31:20", "Avançar com firmeza em Cristo e esperança perfeita", "https://www.churchofjesuschrist.org/study/scriptures/bofm/2-ne/31?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "Mosias 2:17", "Servir ao próximo é servir a Deus", "https://www.churchofjesuschrist.org/study/scriptures/bofm/mosiah/2?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "Mosias 18:8-10", "Carregar fardos uns dos outros e consolar", "https://www.churchofjesuschrist.org/study/scriptures/bofm/mosiah/18?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "Alma 32:21-28", "Fé como semente que cresce com cuidado e paciência", "https://www.churchofjesuschrist.org/study/scriptures/bofm/alma/32?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "Alma 37:35-37", "Aprender sabedoria na juventude e aconselhar-se com o Senhor", "https://www.churchofjesuschrist.org/study/scriptures/bofm/alma/37?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "Éter 12:27", "Fraquezas tornadas forças pela graça de Cristo", "https://www.churchofjesuschrist.org/study/scriptures/bofm/ether/12?lang=por"),
    ("Livro de Mórmon", "LIV-BOM", "Morôni 7:45-48", "Caridade como o puro amor de Cristo", "https://www.churchofjesuschrist.org/study/scriptures/bofm/moro/7?lang=por"),
    ("Doutrina e Convênios", "DOC-COV", "D&C 1:37-38", "Examinar mandamentos e dar ouvidos à voz do Senhor", "https://www.churchofjesuschrist.org/study/scriptures/dc-testament/dc/1?lang=por"),
    ("Doutrina e Convênios", "DOC-COV", "D&C 8:2-3", "Revelação falando à mente e ao coração pelo Espírito", "https://www.churchofjesuschrist.org/study/scriptures/dc-testament/dc/8?lang=por"),
    ("Doutrina e Convênios", "DOC-COV", "D&C 19:23", "Aprender ouvindo e andando na mansidão do Espírito", "https://www.churchofjesuschrist.org/study/scriptures/dc-testament/dc/19?lang=por"),
    ("Doutrina e Convênios", "DOC-COV", "D&C 45:57", "Tomar o Espírito Santo por guia e não ser abalado", "https://www.churchofjesuschrist.org/study/scriptures/dc-testament/dc/45?lang=por"),
    ("Doutrina e Convênios", "DOC-COV", "D&C 82:10", "Fidelidade e paz ligadas ao cumprimento do que se promete", "https://www.churchofjesuschrist.org/study/scriptures/dc-testament/dc/82?lang=por"),
    ("Doutrina e Convênios", "DOC-COV", "D&C 88:63", "Aproximar-se de Deus para que Ele se aproxime de você", "https://www.churchofjesuschrist.org/study/scriptures/dc-testament/dc/88?lang=por"),
    ("Doutrina e Convênios", "DOC-COV", "D&C 121:45-46", "Virtude, compaixão, paciência e constância do Espírito", "https://www.churchofjesuschrist.org/study/scriptures/dc-testament/dc/121?lang=por"),
    ("Pérola de Grande Valor", "PER-PGV", "Moisés 1:39", "A obra e a glória de Deus: imortalidade e vida eterna", "https://www.churchofjesuschrist.org/study/scriptures/pgp/moses/1?lang=por"),
    ("Pérola de Grande Valor", "PER-PGV", "Moisés 7:18", "União de corações e mente, sem pobres entre eles", "https://www.churchofjesuschrist.org/study/scriptures/pgp/moses/7?lang=por"),
    ("Pérola de Grande Valor", "PER-PGV", "Abraão 3:22-25", "Identidade pré-mortal, propósito e prova de fidelidade", "https://www.churchofjesuschrist.org/study/scriptures/pgp/abr/3?lang=por"),
    ("Pérola de Grande Valor", "PER-PGV", "Joseph Smith — História 1:14-20", "Buscar luz em oração vocal e ouvir o chamado do céu", "https://www.churchofjesuschrist.org/study/scriptures/pgp/js-h/1?lang=por"),
]

ANGULOS_APLICACAO = [
    ("Aplicação no dia a dia", "Como posso transformar esse princípio em uma atitude simples hoje?"),
    ("Leitura dos últimos dias", "De que maneira essa passagem ajuda a manter calma e clareza nos últimos dias?"),
    ("Conexão com A Liahona", "Como essa ideia dialoga com mensagens de fé, família e discipulado na revista A Liahona?"),
]


def _proximo_lote():
    os.makedirs(IMP_DIR, exist_ok=True)
    existentes = [
        n for n in os.listdir(IMP_DIR)
        if n.startswith("escrituras_ricas_lote_") and n.endswith(".json")
    ]
    return len(existentes) + 1


def gerar_lote_rico(quantidade=60):
    qtd = max(1, min(3000, int(quantidade)))
    lote_num = _proximo_lote()
    itens = []

    for i in range(qtd):
        area, prefixo, ref, foco, url = CATALOGO_REFERENCIAS[i % len(CATALOGO_REFERENCIAS)]
        rotulo_angulo, pergunta = ANGULOS_APLICACAO[(i + (i // len(CATALOGO_REFERENCIAS))) % len(ANGULOS_APLICACAO)]
        cod = f"{lote_num:02d}-{i+1:04d}"

        itens.append(
            {
                "id": f"RIC-{prefixo}-{cod}",
                "area": area,
                "tema": f"{foco} ({ref}) — {rotulo_angulo}",
                "referencia": ref,
                "resumo_escritura": f"{foco}. Pergunta de estudo: {pergunta}",
                "valor_principio": f"Em {ref}, destaca-se {foco.lower()} como base de crescimento e direção.",
                "ultimos_dias": (
                    f"Na leitura dos últimos dias, {ref} convida a responder: {pergunta.lower()}"
                ),
                "discursos": [
                    f"Estudo das escrituras, Vem, e Segue-Me e mensagens da revista A Liahona sobre {ref}."
                ],
                "links": [url],
                "videos_pt": [
                    f"https://www.youtube.com/results?search_query={ref.replace(' ', '+')}+{foco.split(',')[0].replace(' ', '+')}+portugues"
                ],
            }
        )

    caminho = os.path.join(IMP_DIR, f"escrituras_ricas_lote_{lote_num:02d}.json")
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)

    return {
        "status": "lote_rico_gerado",
        "lote": lote_num,
        "arquivo": caminho,
        "quantidade": len(itens),
    }


def main():
    qtd = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    print(json.dumps(gerar_lote_rico(qtd), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
