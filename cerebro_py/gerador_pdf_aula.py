import json
import os
import re
import sys
import textwrap
import unicodedata

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from professor_hibrido import dar_aula  # noqa: E402
from voz_e_midia import preparar_pacote_midia  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
PDF_OUT_DIR = os.path.join(BASE_DIR, "dados", "exportacoes_pdf")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "aula").strip().lower())
    return limpo.strip("_")[:50] or "aula"


def _ascii_seguro(texto):
    normalizado = unicodedata.normalize("NFD", str(texto or ""))
    sem_acentos = "".join(ch for ch in normalizado if unicodedata.category(ch) != "Mn")
    return "".join(ch if 32 <= ord(ch) <= 126 else " " for ch in sem_acentos)


def _escapar_pdf(texto):
    limpo = _ascii_seguro(texto)
    return limpo.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _montar_pdf_bytes(linhas):
    linhas_por_pagina = 46
    margem_x = 45
    topo_y = 755
    espaco_linha = 15

    paginas = [
        linhas[i : i + linhas_por_pagina]
        for i in range(0, max(1, len(linhas)), linhas_por_pagina)
    ]

    objetos = []
    # Obj 1: Catalog
    objetos.append("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")

    # Obj 2: Pages (preenchido depois)
    kids_refs = []
    num_objs_base = 3
    font_obj_num = num_objs_base + len(paginas) * 2
    page_obj_nums = []
    content_obj_nums = []

    for idx in range(len(paginas)):
        p_num = num_objs_base + idx * 2
        c_num = p_num + 1
        page_obj_nums.append(p_num)
        content_obj_nums.append(c_num)
        kids_refs.append(f"{p_num} 0 R")

    objetos.append(
        f"2 0 obj\n<< /Type /Pages /Kids [{' '.join(kids_refs)}] /Count {len(paginas)} >>\nendobj\n"
    )

    for idx, grupo_linhas in enumerate(paginas):
        p_num = page_obj_nums[idx]
        c_num = content_obj_nums[idx]

        comandos = ["BT", "/F1 11 Tf", f"{margem_x} {topo_y} Td"]
        primeira = True
        for ln in grupo_linhas:
            esc = _escapar_pdf(ln)
            if primeira:
                comandos.append(f"({esc}) Tj")
                primeira = False
            else:
                comandos.append(f"0 -{espaco_linha} Td ({esc}) Tj")
        comandos.append("ET")
        stream_str = "\n".join(comandos) + "\n"
        stream_bytes = stream_str.encode("latin-1", errors="replace")

        objetos.append(
            f"{p_num} 0 obj\n"
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 {font_obj_num} 0 R >> >> "
            f"/Contents {c_num} 0 R >>\nendobj\n"
        )
        objetos.append(
            f"{c_num} 0 obj\n"
            f"<< /Length {len(stream_bytes)} >>\n"
            f"stream\n{stream_str}endstream\nendobj\n"
        )

    objetos.append(
        f"{font_obj_num} 0 obj\n"
        f"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    )

    pdf_parts = ["%PDF-1.4\n".encode("latin-1")]
    offsets = [0]

    for obj in objetos:
        raw = obj.encode("latin-1", errors="replace")
        offsets.append(sum(len(p) for p in pdf_parts))
        pdf_parts.append(raw)

    xref_pos = sum(len(p) for p in pdf_parts)
    total_objs = len(objetos) + 1
    xref_linhas = [f"xref\n0 {total_objs}\n", "0000000000 65535 f \n"]
    for off in offsets[1:]:
        xref_linhas.append(f"{off:010d} 00000 n \n")

    trailer = (
        f"trailer\n<< /Size {total_objs} /Root 1 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n"
    )

    pdf_parts.append("".join(xref_linhas).encode("latin-1"))
    pdf_parts.append(trailer.encode("latin-1"))
    return b"".join(pdf_parts)


def gerar_pdf_da_aula(consulta):
    os.makedirs(PDF_OUT_DIR, exist_ok=True)
    aula = dar_aula(consulta)
    midia = preparar_pacote_midia(aula)

    bruto = [
        "MAIA - BIBLIOTECA DO EVANGELHO E ULTIMOS DIAS",
        f"Consulta: {aula.get('consulta', consulta)}",
        f"Registro principal: {aula.get('id_principal', '')} | Motor: {aula.get('motor', 'python')}",
        "-" * 72,
        "AULA:",
    ]

    for paragrafo in str(aula.get("aula_texto", "")).splitlines():
        if not paragrafo.strip():
            bruto.append("")
        else:
            bruto.extend(textwrap.wrap(paragrafo.strip(), width=86))

    refs = aula.get("referencias") or []
    if refs:
        bruto.append("")
        bruto.append("REFERENCIAS:")
        for r in refs:
            bruto.extend(textwrap.wrap(f"* {r}", width=86))

    discursos = aula.get("discursos") or []
    if discursos:
        bruto.append("")
        bruto.append("DISCURSOS / CONFERENCIA / LIAHONA:")
        for d in discursos:
            bruto.extend(textwrap.wrap(f"* {d}", width=86))

    links = midia.get("links_oficiais_e_estudo") or []
    if links:
        bruto.append("")
        bruto.append("LINKS DE ESTUDO:")
        for lk in links:
            bruto.extend(textwrap.wrap(f"* {lk}", width=86))

    videos = midia.get("videos_pt") or []
    if videos:
        bruto.append("")
        bruto.append("VIDEOS EM PORTUGUES:")
        for v in videos:
            bruto.extend(textwrap.wrap(f"* {v}", width=86))

    nome_pdf = f"{aula.get('id_principal') or 'aula'}_{_slug(consulta)}.pdf"
    caminho_pdf = os.path.join(PDF_OUT_DIR, nome_pdf)

    pdf_bytes = _montar_pdf_bytes(bruto)
    with open(caminho_pdf, "wb") as f:
        f.write(pdf_bytes)

    return {
        "status": "pdf_gerado",
        "arquivo_pdf": caminho_pdf,
        "tamanho_bytes": len(pdf_bytes),
        "roteiro_audio": midia.get("roteiro_arquivo", ""),
    }


def main():
    consulta = " ".join(sys.argv[1:]).strip()
    if not consulta:
        print('Informe um tema para gerar o PDF. Ex: python cerebro_py/gerador_pdf_aula.py "alicerce e ultimos dias"')
        return
    print(json.dumps(gerar_pdf_da_aula(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
