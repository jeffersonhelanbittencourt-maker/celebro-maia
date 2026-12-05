import json
import os
import re
import sys
import textwrap

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from gerador_pdf_aula import PDF_OUT_DIR, _montar_pdf_bytes  # noqa: E402
from motor_pensamento_profundo import pensar_profundo  # noqa: E402


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "estudo_visual").strip().lower())
    return limpo.strip("_")[:45] or "estudo_visual"


def gerar_pdf_visual(consulta, caminho_imagem=""):
    os.makedirs(PDF_OUT_DIR, exist_ok=True)
    pensamento = pensar_profundo(consulta)
    corpo = str(pensamento.get("pensamento", ""))
    destino_pdf = os.path.join(PDF_OUT_DIR, f"visual_{_slug(consulta)}.pdf")

    try:
        from fpdf import FPDF

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        pdf.set_fill_color(20, 30, 48)
        pdf.set_text_color(245, 248, 255)
        pdf.set_font("Helvetica", "B", 14)
        pdf.multi_cell(0, 9, f"MAIA - ESTUDO VISUAL E RACIOCINIO: {consulta}", fill=True)
        pdf.ln(3)

        if caminho_imagem and os.path.isfile(caminho_imagem):
            try:
                pdf.image(caminho_imagem, w=85)
                pdf.ln(4)
            except Exception:
                pass

        pdf.set_text_color(25, 25, 25)
        pdf.set_font("Helvetica", "", 11)
        for linha in corpo.splitlines():
            pdf.multi_cell(0, 6, linha if linha.strip() else " ")

        pdf.output(destino_pdf)
        motor = "fpdf2_visual"
    except Exception:
        linhas = [
            f"MAIA - ESTUDO VISUAL: {consulta}",
            f"Imagem vinculada: {caminho_imagem or 'nenhuma'}",
            "=" * 72,
        ]
        for ln in corpo.splitlines():
            if not ln.strip():
                linhas.append("")
            else:
                linhas.extend(textwrap.wrap(ln.strip(), width=86))
        with open(destino_pdf, "wb") as f:
            f.write(_montar_pdf_bytes(linhas))
        motor = "pdf_nativo_fallback"

    return {
        "status": "pdf_visual_gerado",
        "motor": motor,
        "consulta": consulta,
        "imagem_usada": caminho_imagem,
        "arquivo_pdf": destino_pdf,
        "tamanho_bytes": os.path.getsize(destino_pdf) if os.path.isfile(destino_pdf) else 0,
    }


def main():
    args = sys.argv[1:]
    if not args:
        print('Uso: python cerebro_py/gerador_pdf_visual_avancado.py "tema de estudo" [caminho_imagem.png]')
        return
    imagem = ""
    if len(args) >= 2 and os.path.isfile(args[-1]):
        imagem = args[-1]
        consulta = " ".join(args[:-1]).strip()
    else:
        consulta = " ".join(args).strip()
    print(json.dumps(gerar_pdf_visual(consulta, caminho_imagem=imagem), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
