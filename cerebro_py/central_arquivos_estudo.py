import glob
import json
import os
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from exportador_estudo import exportar_aula_markdown  # noqa: E402
from gerador_pdf_aula import gerar_pdf_da_aula  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
MD_DIR = os.path.join(BASE_DIR, "dados", "exportacoes")
PDF_DIR = os.path.join(BASE_DIR, "dados", "exportacoes_pdf")
TXT_DIR = os.path.join(BASE_DIR, "dados", "audio_roteiros")


def listar_arquivos():
    return {
        "markdown": sorted(os.path.basename(p) for p in glob.glob(os.path.join(MD_DIR, "*.md"))),
        "pdf": sorted(os.path.basename(p) for p in glob.glob(os.path.join(PDF_DIR, "*.pdf"))),
        "roteiros_txt": sorted(os.path.basename(p) for p in glob.glob(os.path.join(TXT_DIR, "*.txt"))),
    }


def gerar_pacote_completo(consulta):
    md_res = exportar_aula_markdown(consulta)
    pdf_res = gerar_pdf_da_aula(consulta)
    return {
        "status": "pacote_gerado",
        "consulta": consulta,
        "markdown": md_res,
        "pdf": pdf_res,
    }


def main():
    args = sys.argv[1:]
    if not args or args[0].lower() == "listar":
        print(json.dumps(listar_arquivos(), ensure_ascii=False, indent=2))
        return

    if args[0].lower() == "pdf":
        consulta = " ".join(args[1:]).strip()
        if not consulta:
            print('Informe o tema: python cerebro_py/central_arquivos_estudo.py pdf "tema"')
            return
        print(json.dumps(gerar_pdf_da_aula(consulta), ensure_ascii=False, indent=2))
        return

    consulta = " ".join(args).strip()
    print(json.dumps(gerar_pacote_completo(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
