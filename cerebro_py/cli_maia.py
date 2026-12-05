import json
import os
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
RAIZ_PROJETO = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
for caminho in (PASTA_ATUAL, os.path.join(RAIZ_PROJETO, "banco")):
    if caminho not in sys.path:
        sys.path.insert(0, caminho)

from acervo_organizador import distribuir_acervo  # noqa: E402
from perguntar import responder_pergunta  # noqa: E402
from sincronizar_tudo import main as sincronizar_main  # noqa: E402
from validador_memoria import validar_importacoes  # noqa: E402


def mostrar_ajuda():
    print(
        "\nUso do CLI MAIA:\n"
        "  python cerebro_py/cli_maia.py validar\n"
        "  python cerebro_py/cli_maia.py sincronizar\n"
        "  python cerebro_py/cli_maia.py organizar\n"
        "  python cerebro_py/cli_maia.py aula \"sua dúvida aqui\" [--falar] [--json]\n"
    )


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help", "ajuda"):
        mostrar_ajuda()
        return

    comando = args[0].lower()
    resto = args[1:]

    if comando == "validar":
        print(json.dumps(validar_importacoes(), ensure_ascii=False, indent=2))
    elif comando == "sincronizar":
        sincronizar_main()
    elif comando == "organizar":
        print(json.dumps(distribuir_acervo(), ensure_ascii=False, indent=2))
    elif comando == "aula":
        falar = "--falar" in resto
        como_json = "--json" in resto
        termos = [a for a in resto if a not in ("--falar", "--json")]
        if not termos:
            print("Informe um tema ou pergunta após 'aula'.")
            return
        responder_pergunta(" ".join(termos), falar=falar, como_json=como_json)
    else:
        print(f"Comando desconhecido: {comando}")
        mostrar_ajuda()


if __name__ == "__main__":
    main()
