import json
import os
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from professor_hibrido import dar_aula  # noqa: E402


def montar_sessao(consulta):
    aula = dar_aula(consulta)
    refs = aula.get("referencias") or []
    ref_destaque = refs[0] if refs else "Escritura de referência do tema"

    roteiro = {
        "consulta": aula.get("consulta", consulta),
        "id_principal": aula.get("id_principal", ""),
        "etapa_1_leitura_escritura": f"Leia e medite na referência: {ref_destaque}.",
        "etapa_2_explicacao_aula": aula.get("aula_texto", ""),
        "etapa_3_pergunta_reflexao": (
            "Qual atitude prática eu posso tomar hoje para viver esse princípio com mais constância?"
        ),
    }
    return roteiro


def main():
    consulta = " ".join(sys.argv[1:]).strip() or "perseverar e paz nos ultimos dias"
    print(json.dumps(montar_sessao(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
