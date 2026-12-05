#!/usr/bin/env bash
set -u

cd ~/projetos/maia-cerebro-hibrido || exit 1
QTD="${1:-40}"
python cerebro_py/gerador_memoria_escrituras.py "$QTD"
python cerebro_py/ingestor_universal.py
./scripts/sincronizar_tudo.sh
