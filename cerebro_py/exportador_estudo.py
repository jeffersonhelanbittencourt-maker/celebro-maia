import json
import os
import re
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from professor_hibrido import dar_aula  # noqa: E402
from voz_e_midia import preparar_pacote_midia  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(PASTA_ATUAL, ".."))
EXPORT_DIR = os.path.join(BASE_DIR, "dados", "exportacoes")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "estudo").strip().lower())
    return limpo.strip("_")[:50] or "estudo"


def exportar_aula_markdown(consulta):
    os.makedirs(EXPORT_DIR, exist_ok=True)
    aula = dar_aula(consulta)
    midia = preparar_pacote_midia(aula)

    nome_arquivo = f"{aula.get('id_principal') or 'aula'}_{_slug(consulta)}.md"
    caminho_md = os.path.join(EXPORT_DIR, nome_arquivo)

    linhas = [
        f"# Estudo MAIA: {aula.get('consulta', consulta)}",
        "",
        f"- **Motor utilizado:** `{aula.get('motor', 'python')}`",
        f"- **ID principal:** `{aula.get('id_principal', '')}`",
        "",
        "## Aula",
        "",
        aula.get("aula_texto", ""),
        "",
    ]

    refs = aula.get("referencias") or []
    if refs:
        linhas.append("## Referências")
        linhas.append("")
        for r in refs:
            linhas.append(f"- {r}")
        linhas.append("")

    discursos = aula.get("discursos") or []
    if discursos:
        linhas.append("## Discursos e Conferência / Liahona")
        linhas.append("")
        for d in discursos:
            linhas.append(f"- {d}")
        linhas.append("")

    links = midia.get("links_oficiais_e_estudo") or []
    if links:
        linhas.append("## Links de Estudo")
        linhas.append("")
        for lk in links:
            linhas.append(f"- {lk}")
        linhas.append("")

    videos = midia.get("videos_pt") or []
    if videos:
        linhas.append("## Vídeos e Buscas em Português")
        linhas.append("")
        for v in videos:
            linhas.append(f"- {v}")
        linhas.append("")

    with open(caminho_md, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas).strip() + "\n")

    return {
        "status": "exportado",
        "arquivo_markdown": caminho_md,
        "roteiro_audio": midia.get("roteiro_arquivo", ""),
    }


def main():
    consulta = " ".join(sys.argv[1:]).strip()
    if not consulta:
        print("Informe o tema para exportar. Ex: python cerebro_py/exportador_estudo.py vigilância espiritual")
        return
    print(json.dumps(exportar_aula_markdown(consulta), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
