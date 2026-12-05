import json
import os
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from professor_hibrido import dar_aula  # noqa: E402


def resumir_aula(consulta):
    aula = dar_aula(consulta)
    linhas = [
        linha.strip()
        for linha in str(aula.get("aula_texto", "")).splitlines()
        if linha.strip()
    ]
    topicos = linhas[:4]
    return {
        "consulta": aula.get("consulta", consulta),
        "id_principal": aula.get("id_principal", ""),
        "referencias": aula.get("referencias", []),
        "resumo_topicos": topicos,
    }


def main():
    consulta = " ".join(sys.argv[1:]).strip() or "testemunho e paciencia nos ultimos dias"
    print(json.dumps(resumir_aula(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
