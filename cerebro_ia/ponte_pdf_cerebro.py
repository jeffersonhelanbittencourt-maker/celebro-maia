import json, os, re, sys
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DADOS_JSON = os.path.join(BASE_DIR, "cerebro_ia", "dados", "base_cerebro.json")
EMBUTIDA_JS = os.path.join(BASE_DIR, "app_web", "base_embutida.js")
OUT_PDF_DIR = os.path.join(BASE_DIR, "cerebro_ia", "pdfs_gerados")

def _carregar_base():
    if os.path.exists(DADOS_JSON):
        try:
            with open(DADOS_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {"itens": [], "ronda": [], "pdfs_importados": []}

def _salvar_base(data):
    os.makedirs(os.path.dirname(DADOS_JSON), exist_ok=True)
    with open(DADOS_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.makedirs(os.path.dirname(EMBUTIDA_JS), exist_ok=True)
    with open(EMBUTIDA_JS, "w", encoding="utf-8") as f:
        f.write("window.BASE_CEREBRO = " + json.dumps(data, ensure_ascii=False) + ";\n")

def importar_texto_pdf(titulo, texto, modulo="estudos"):
    data = _carregar_base()
    if "pdfs_importados" not in data or not isinstance(data["pdfs_importados"], list):
        data["pdfs_importados"] = []
    entrada = {
        "titulo": titulo.strip() or "Documento PDF",
        "modulo": modulo.strip() or "estudos",
        "texto": texto.strip(),
        "atualizado_em": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    data["pdfs_importados"].append(entrada)
    _salvar_base(data)
    return entrada

def _escapar_pdf(txt):
    limpo = re.sub(r"[^\x20-\x7EáéíóúâêôãõçÁÉÍÓÚÂÊÔÃÕÇ\n]", " ", str(txt or ""))
    return limpo.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

def gerar_pdf_simples(titulo, corpo, nome_arquivo=None):
    os.makedirs(OUT_PDF_DIR, exist_ok=True)
    if not nome_arquivo:
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", (titulo or "maia_estudo").strip().lower())[:40] or "maia_estudo"
        nome_arquivo = f"{slug}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    if not nome_arquivo.endswith(".pdf"):
        nome_arquivo += ".pdf"

    caminho = os.path.join(OUT_PDF_DIR, nome_arquivo)
    linhas = [titulo or "MAIA - Estudo e Reflexao", ""]
    for paragrafo in str(corpo or "").splitlines():
        p = paragrafo.strip()
        if not p:
            linhas.append("")
            continue
        while len(p) > 82:
            corte = p.rfind(" ", 0, 82)
            if corte <= 0:
                corte = 82
            linhas.append(p[:corte])
            p = p[corte:].strip()
        linhas.append(p)

    # Pagina com ate 46 linhas
    y_ini = 760
    passo = 15
    stream_partes = ["BT", "/F1 11 Tf", f"50 {y_ini} Td"]
    for idx, ln in enumerate(linhas[:46]):
        if idx > 0:
            stream_partes.append(f"0 -{passo} Td")
        stream_partes.append(f"({_escapar_pdf(ln)}) Tj")
    stream_partes.append("ET")
    stream_str = "\n".join(stream_partes)
    stream_bytes = stream_str.encode("latin-1", errors="replace")

    obj1 = "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    obj2 = "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    obj3 = "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n"
    obj4 = f"4 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n{stream_str}\nendstream\nendobj\n"
    obj5 = "5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"

    cab = "%PDF-1.4\n"
    pos = len(cab.encode("latin-1"))
    offsets = [0]
    for o in (obj1, obj2, obj3, obj4, obj5):
        offsets.append(pos)
        pos += len(o.encode("latin-1"))

    xref_pos = pos
    xref = [f"xref\n0 {len(offsets)}", "0000000000 65535 f "]
    for off in offsets[1:]:
        xref.append(f"{off:010d} 00000 n ")
    trailer = f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"

    with open(caminho, "wb") as f:
        f.write(cab.encode("latin-1"))
        for o in (obj1, obj2, obj3, obj4, obj5):
            f.write(o.encode("latin-1"))
        f.write(("\n".join(xref) + "\n" + trailer).encode("latin-1"))

    return caminho

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "gerar":
        arq = gerar_pdf_simples(sys.argv[2], " ".join(sys.argv[3:]) or "Conteudo gerado pelo MAIA.")
        print("PDF gerado:", arq)
    elif len(sys.argv) >= 3 and sys.argv[1] == "sincronizar":
        _salvar_base(_carregar_base())
        print("Cerebro sincronizado com app_web/base_embutida.js")
    else:
        print("Uso: python3 cerebro_ia/ponte_pdf_cerebro.py gerar 'Titulo' 'Texto' | sincronizar")
