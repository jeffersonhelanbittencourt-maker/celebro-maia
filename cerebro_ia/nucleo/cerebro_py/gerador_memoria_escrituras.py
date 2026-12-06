import json
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMP_DIR = os.path.join(BASE_DIR, "dados", "importacoes")

FONTES_ESCRITURAS = [
    (
        "Bíblia — Velho Testamento",
        "BIB-VT",
        "https://www.churchofjesuschrist.org/study/scriptures/ot?lang=por",
        ["Gênesis", "Êxodo", "Salmos", "Provérbios", "Isaías", "Malaquias"],
    ),
    (
        "Bíblia — Novo Testamento",
        "BIB-NT",
        "https://www.churchofjesuschrist.org/study/scriptures/nt?lang=por",
        ["Mateus", "Marcos", "Lucas", "João", "Romanos", "Efésios", "Tiago"],
    ),
    (
        "Livro de Mórmon",
        "LIV-BOM",
        "https://www.churchofjesuschrist.org/study/scriptures/bofm?lang=por",
        ["1 Néfi", "2 Néfi", "Jacó", "Mosias", "Alma", "Helamã", "3 Néfi", "Morôni"],
    ),
    (
        "Doutrina e Convênios",
        "DOC-COV",
        "https://www.churchofjesuschrist.org/study/scriptures/dc-testament?lang=por",
        ["D&C 1", "D&C 8", "D&C 19", "D&C 45", "D&C 82", "D&C 88", "D&C 121"],
    ),
    (
        "Pérola de Grande Valor",
        "PER-PGV",
        "https://www.churchofjesuschrist.org/study/scriptures/pgp?lang=por",
        ["Moisés 1", "Moisés 7", "Abraão 3", "JS—História 1", "Regras de Fé"],
    ),
]

TEMAS_ESTUDO = [
    ("Fé em Jesus Cristo", "A fé sincera impulsiona escolhas firmes e confiança no futuro.", "Nos últimos dias, a fé ativa mantém o discípulo firme mesmo quando o cenário externo muda."),
    ("Arrependimento e Recomeço", "Reconhecer falhas e recomeçar com humildade renova a paz e o crescimento.", "Nos últimos dias, ter um caminho contínuo de renovação evita o peso da culpa paralisante."),
    ("Oração e Escuta Espiritual", "Conversar com Deus com sinceridade e atenção traz serenidade e clareza.", "Nos últimos dias, cultivar escuta espiritual ajuda a discernir o que realmente importa."),
    ("Paz em Meio às Provas", "Firmar o alicerce em Cristo traz estabilidade mesmo quando surgem tempestades.", "Nos últimos dias, a paz interior é uma proteção real contra o medo e a ansiedade."),
    ("Caridade e Serviço ao Próximo", "Amar, perdoar e ajudar de forma prática aproxima as pessoas e edifica o lar.", "Nos últimos dias, o serviço sincero mantém viva a compaixão em tempos frios ou apressados."),
    ("Guarda de Convênios e Integridade", "Cumprir compromissos com honestidade e constância constrói confiança duradoura.", "Nos últimos dias, a integridade ajuda a não se desviar diante de pressões fáceis."),
    ("Esperança e Perseverança", "Manter o olhar na esperança e avançar um passo de cada vez evita o desânimo.", "Nos últimos dias, a perseverança paciente sustenta o ritmo mesmo em processos longos."),
    ("Sabedoria, Estudo e Discernimento", "Buscar luz com humildade e reflexão ajuda a avaliar ideias com clareza.", "Nos últimos dias, o discernimento protege contra enganos, exageros e confusão."),
    ("União no Lar e Gratidão", "Cultivar paciência, gratidão e respeito no dia a dia fortalece laços essenciais.", "Nos últimos dias, um lar guiado por bons princípios oferece refúgio e equilíbrio."),
    ("Coligação, Luz e Testemunho", "Compartilhar luz com simplicidade e bondade convida outras pessoas à esperança.", "Nos últimos dias, a coligação reúne corações que buscam verdade, paz e propósito."),
]


def _proximo_indice_lote():
    os.makedirs(IMP_DIR, exist_ok=True)
    existentes = [
        n for n in os.listdir(IMP_DIR)
        if n.startswith("memoria_escrituras_lote_") and n.endswith(".json")
    ]
    return len(existentes) + 1


def gerar_lote_escrituras(quantidade=40):
    qtd = max(1, min(2000, int(quantidade)))
    idx_lote = _proximo_indice_lote()
    registros = []

    for i in range(qtd):
        area, prefixo, url_base, livros = FONTES_ESCRITURAS[i % len(FONTES_ESCRITURAS)]
        titulo_tema, principio, ult_dias = TEMAS_ESTUDO[(i + (i // len(FONTES_ESCRITURAS))) % len(TEMAS_ESTUDO)]
        livro_ref = livros[(i // len(FONTES_ESCRITURAS)) % len(livros)]
        codigo_num = f"{idx_lote:02d}-{i+1:04d}"

        registros.append(
            {
                "id": f"MEM-{prefixo}-{codigo_num}",
                "area": area,
                "tema": f"{titulo_tema} — Estudo em {livro_ref}",
                "referencia": f"{livro_ref} (Estudo de {area})",
                "resumo_escritura": (
                    f"Estudo temático sobre {titulo_tema.lower()} com base em {livro_ref} "
                    f"no acervo de {area}."
                ),
                "valor_principio": principio,
                "ultimos_dias": ult_dias,
                "discursos": [
                    f"Estudos das escrituras, Vem, e Segue-Me e mensagens da revista A Liahona ({titulo_tema})."
                ],
                "links": [url_base],
                "videos_pt": [
                    f"https://www.youtube.com/results?search_query={titulo_tema.replace(' ', '+')}+{livro_ref.replace(' ', '+')}+portugues"
                ],
            }
        )

    nome_arq = f"memoria_escrituras_lote_{idx_lote:02d}.json"
    caminho = os.path.join(IMP_DIR, nome_arq)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(registros, f, ensure_ascii=False, indent=2)

    return {
        "status": "lote_escrituras_gerado",
        "lote": idx_lote,
        "arquivo": caminho,
        "quantidade_gerada": len(registros),
    }


def main():
    qtd = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    print(json.dumps(gerar_lote_escrituras(qtd), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
