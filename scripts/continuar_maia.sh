#!/usr/bin/env bash
set -u

cd ~/projetos/maia-cerebro-hibrido || exit 1
python cerebro_py/importar_pdfs_acervo.py
python cerebro_py/ingestor_universal.py
./scripts/sincronizar_tudo.sh
python cerebro_py/diagnostico_maia.py
