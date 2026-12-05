#!/usr/bin/env bash
set -u

cd ~/projetos/maia-cerebro-hibrido || exit 1
python cerebro_py/memoria_pesquisas_maia.py "$@"
