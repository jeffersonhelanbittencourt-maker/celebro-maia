#!/usr/bin/env bash
set -e

cd ~/projetos/maia-cerebro-hibrido
python cerebro_py/ingestor_universal.py
./scripts/sincronizar_tudo.sh
python cerebro_py/explorador_acervo_livros.py "liahona"
python cerebro_py/orquestrador_midia_pdf.py "livros liahona e paz nos ultimos dias"
