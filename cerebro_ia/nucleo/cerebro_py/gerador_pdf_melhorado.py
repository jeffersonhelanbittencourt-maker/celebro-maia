import datetime
import json
import os
import re
import sys
import textwrap
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PDF_DIR = os.path.join(BASE_DIR, "dados", "exportacoes_pdf")
ESTADO_COMP_PATH = os.path.join(BASE_DIR, "dados", "exportacoes", "estado_compositor_maia.json")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "documento_maia").strip().lower())
    return limpo.strip("_")[:45] or "documento_maia"


def _ascii_seguro(texto):
    norm = unicodedata.normalize("NFD", str(texto or ""))
    sem = "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")
    return "".join(ch if (32 <= ord(ch) <= 126 or ch in "\n\r\t") else " " for ch in sem)


def _ler_ultimo_texto_compositor():
    if os.path.isfile(ESTADO_COMP_PATH):
        try:
            with open(ESTADO_COMP_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return str(data.get("ultimo_texto") or "").strip(), str(data.get("ultimo_tema") or "").strip()
        except Exception:
            pass
    return "", ""


def _gerar_com_reportlab(caminho_pdf, titulo, subtitulo, corpo, notas, estilo):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    largura, altura = A4
    c = canvas.Canvas(caminho_pdf, pagesize=A4)

    if estilo == "escuro_calmo":
        cor_fundo = colors.HexColor("#0F172A")
        cor_faixa = colors.HexColor("#1E293B")
        cor_acento = colors.HexColor("#38BDF8")
        cor_titulo = colors.HexColor("#F8FAFC")
        cor_texto = colors.HexColor("#E2E8F0")
        cor_muted = colors.HexColor("#94A3B8")
    elif estilo == "dourado_classico":
        cor_fundo = colors.HexColor("#FFFBEB")
        cor_faixa = colors.HexColor("#FEF3C7")
        cor_acento = colors.HexColor("#B45309")
        cor_titulo = colors.HexColor("#451A03")
        cor_texto = colors.HexColor("#292524")
        cor_muted = colors.HexColor("#78350F")
    else:
        # claro_estudo
        cor_fundo = colors.HexColor("#F8FAFC")
        cor_faixa = colors.HexColor("#E0F2FE")
        cor_acento = colors.HexColor("#0369A1")
        cor_titulo = colors.HexColor("#0F172A")
        cor_texto = colors.HexColor("#1E293B")
        cor_muted = colors.HexColor("#475569")

    def desenhar_moldura_e_cabecalho():
        c.setFillColor(cor_fundo)
        c.rect(0, 0, largura, altura, stroke=0, fill=1)

        c.setFillColor(cor_faixa)
        c.roundRect(32, altura - 122, largura - 64, 88, 12, stroke=1, fill=1)
        c.setStrokeColor(cor_acento)
        c.setLineWidth(1.5)
        c.roundRect(32, altura - 122, largura - 64, 88, 12, stroke=1, fill=1)

        c.setFillColor(cor_acento)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(48, altura - 52, "MAIA // CADERNO DE ESTUDO E REFLEXAO (LOCAL)")

        c.setFillColor(cor_titulo)
        c.setFont("Helvetica-Bold", 15)
        tit_limpo = _ascii_seguro(titulo)[:72]
        c.drawString(48, altura - 74, tit_limpo)

        if subtitulo:
            c.setFillColor(cor_muted)
            c.setFont("Helvetica", 10)
            c.drawString(48, altura - 95, _ascii_seguro(subtitulo)[:92])

        c.setStrokeColor(cor_acento)
        c.setLineWidth(0.8)
        c.line(32, 46, largura - 32, 46)

        c.setFillColor(cor_muted)
        c.setFont("Helvetica", 8.5)
        data_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        c.drawString(36, 30, f"Gerado em: {data_str}  |  Estilo: {estilo}")
        c.drawRightString(largura - 36, 30, f"Pagina {c.getPageNumber()}")

    desenhar_moldura_e_cabecalho()
    y = altura - 152
    margem_x = 42
    largura_chars = 86

    paragrafos = [p.strip() for p in _ascii_seguro(corpo).split("\n\n") if p.strip()]
    for par in paragrafos:
        linhas = []
        for bloco in par.splitlines():
            linhas.extend(textwrap.wrap(bloco.strip(), width=largura_chars) or [""])

        for ln in linhas:
            if y < 74:
                c.showPage()
                desenhar_moldura_e_cabecalho()
                y = altura - 152
            c.setFillColor(cor_texto)
            c.setFont("Helvetica", 11)
            c.drawString(margem_x, y, ln)
            y -= 17
        y -= 10

    if notas:
        if y < 120:
            c.showPage()
            desenhar_moldura_e_cabecalho()
            y = altura - 152

        y -= 8
        c.setFillColor(cor_acento)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margem_x, y, "Pontos de Aplicacao e Reflexao")
        y -= 18

        for n in notas:
            for ln in textwrap.wrap(f"- {_ascii_seguro(n)}", width=largura_chars - 2):
                if y < 74:
                    c.showPage()
                    desenhar_moldura_e_cabecalho()
                    y = altura - 152
                c.setFillColor(cor_texto)
                c.setFont("Helvetica", 10.5)
                c.drawString(margem_x + 6, y, ln)
                y -= 16

    c.save()


def _gerar_com_fpdf(caminho_pdf, titulo, subtitulo, corpo, notas):
    from fpdf import FPDF

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.multi_cell(0, 8, _ascii_seguro(titulo))
    if subtitulo:
        pdf.set_font("Helvetica", "I", 10)
        pdf.multi_cell(0, 6, _ascii_seguro(subtitulo))
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 11)
    for par in [p.strip() for p in _ascii_seguro(corpo).split("\n\n") if p.strip()]:
        pdf.multi_cell(0, 6, par)
        pdf.ln(3)
    if notas:
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 11)
        pdf.multi_cell(0, 6, "Pontos de Aplicacao e Reflexao")
        pdf.set_font("Helvetica", "", 10)
        for n in notas:
            pdf.multi_cell(0, 6, f"- {_ascii_seguro(n)}")
    pdf.output(caminho_pdf)


def gerar_pdf_melhorado(titulo, subtitulo="", corpo="", notas=None, estilo="claro_estudo"):
    os.makedirs(PDF_DIR, exist_ok=True)
    if notas is None:
        notas = [
            "Qual ideia deste estudo faz mais sentido para a sua rotina hoje?",
            "Como aplicar este principio com calma, constancia e simplicidade?",
        ]

    if not str(corpo or "").strip():
        ult_txt, ult_tema = _ler_ultimo_texto_compositor()
        if ult_txt:
            corpo = ult_txt
            if not subtitulo and ult_tema:
                subtitulo = f"Tema: {ult_tema}"
        else:
            corpo = (
                "Estudo e reflexao preparados localmente pelo cerebro MAIA.\n\n"
                "Conectar escrituras, revista A Liahona e o contexto dos ultimos dias "
                "ajuda a cultivar clareza, paz interior e firmeza no dia a dia."
            )

    destino = os.path.join(PDF_DIR, f"caderno_{_slug(titulo)}_{_slug(estilo)}.pdf")

    try:
        _gerar_com_reportlab(destino, titulo, subtitulo, corpo, notas, estilo)
        motor = "reportlab_layout"
    except Exception:
        try:
            _gerar_com_fpdf(destino, titulo, subtitulo, corpo, notas)
            motor = "fpdf_layout"
        except Exception as exc:
            return {
                "status": "erro_gerar_pdf",
                "arquivo": destino,
                "detalhe": str(exc),
            }

    return {
        "status": "pdf_melhorado_gerado",
        "motor": motor,
        "estilo": estilo,
        "arquivo": destino,
        "tamanho_bytes": os.path.getsize(destino),
    }


def main():
    args = sys.argv[1:]
    if not args:
        print(
            'Uso: python cerebro_py/gerador_pdf_melhorado.py "Titulo" "Subtitulo" "Corpo ou vazio para usar ultimo texto" '
            '[claro_estudo|escuro_calmo|dourado_classico]'
        )
        return

    titulo = args[0]
    subtitulo = args[1] if len(args) > 1 else "Estudo das Escrituras, A Liahona e Ultimos Dias"
    corpo = args[2] if len(args) > 2 else ""
    estilo = args[3] if len(args) > 3 else "claro_estudo"
    print(json.dumps(gerar_pdf_melhorado(titulo, subtitulo, corpo, estilo=estilo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
