import os
import subprocess
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PY = sys.executable


def rodar(partes):
    subprocess.run([PY] + partes, cwd=RAIZ, check=False)


def main():
    args = sys.argv[1:]
    if not args:
        print(
            "\nAtalhos Rápidos MAIA:\n"
            "  python cerebro_py/menu_rapido.py tudo         -> valida, sincroniza, organiza e verifica\n"
            "  python cerebro_py/menu_rapido.py stats        -> mostra estatísticas do cérebro\n"
            "  python cerebro_py/menu_rapido.py ref <termo>  -> busca por referência de escritura\n"
            "  python cerebro_py/menu_rapido.py sessao <tema>-> gera sessão de estudo guiado\n"
            "  python cerebro_py/menu_rapido.py aula <tema>  -> abre aula completa\n"
        )
        return

    cmd = args[0].lower()
    resto = args[1:]

    if cmd == "tudo":
        rodar(["cerebro_py/cli_maia.py", "validar"])
        rodar(["cerebro_py/cli_maia.py", "sincronizar"])
        rodar(["cerebro_py/cli_maia.py", "organizar"])
        rodar(["cerebro_py/verificador_integridade.py"])
    elif cmd == "stats":
        rodar(["cerebro_py/estatisticas_cerebro.py"])
    elif cmd == "ref":
        rodar(["cerebro_py/buscador_referencias.py"] + resto)
    elif cmd == "sessao":
        rodar(["cerebro_py/sessao_estudo.py"] + resto)
    elif cmd == "aula":
        rodar(["cerebro_py/cli_maia.py", "aula"] + resto)
    else:
        print(f"Atalho desconhecido: {cmd}")


if __name__ == "__main__":
    main()
