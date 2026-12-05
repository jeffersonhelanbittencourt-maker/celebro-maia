import json
import os

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from organizador_tematico_acervo import organizar_por_area  # noqa: E402


def resumo_celular():
    org = organizar_por_area()
    if org.get("status") != "organizado_com_sucesso":
        return org

    areas_contagem = {
        nome: info.get("quantidade", 0)
        for nome, info in (org.get("areas") or {}).items()
    }

    return {
        "status": "resumo_pronto",
        "total_registros": org.get("total_registros", 0),
        "total_areas": org.get("total_areas", 0),
        "contagem_por_area": areas_contagem,
        "sugestao_de_estudo": "Escolha uma area, gere um card ou PDF e ouça o roteiro no celular.",
    }


def main():
    print(json.dumps(resumo_celular(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
