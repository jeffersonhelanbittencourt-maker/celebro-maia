import json
import os
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from auditor_lacunas_acervo import auditar_lacunas  # noqa: E402


def gerar_plano():
    aud = auditar_lacunas()
    if aud.get("status") != "auditoria_concluida":
        return aud

    cobertura = aud.get("cobertura_por_eixo", {})
    prioridades = sorted(cobertura.items(), key=lambda x: x[1])

    plano = []
    for idx, (eixo, qtd) in enumerate(prioridades, start=1):
        plano.append(
            {
                "prioridade": idx,
                "eixo_do_site": eixo,
                "registros_atuais": qtd,
                "acao_recomendada": (
                    "Adicionar novos JSONs tematicos em dados/importacoes/ ou colocar textos/links em dados/entrada_bruta/ "
                    "e rodar python cerebro_py/ingestor_universal.py e ./scripts/sincronizar_tudo.sh."
                ),
            }
        )

    return {
        "status": "plano_encache_gerado",
        "total_registros": aud.get("total_registros_base", 0),
        "plano_prioritario": plano,
    }


def main():
    print(json.dumps(gerar_plano(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
