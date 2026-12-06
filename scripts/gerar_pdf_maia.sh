#!/usr/bin/env bash
set -u

cd ~/projetos/maia-cerebro-hibrido || exit 1
TITULO="${1:-Caderno de Estudo MAIA}"
SUBTITULO="${2:-Escrituras, A Liahona e Ultimos Dias}"
CORPO="${3:-}"
ESTILO="${4:-claro_estudo}"

python cerebro_py/gerador_pdf_melhorado.py "$TITULO" "$SUBTITULO" "$CORPO" "$ESTILO"
