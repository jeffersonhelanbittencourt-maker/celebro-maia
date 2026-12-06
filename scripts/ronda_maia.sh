#!/usr/bin/env bash
set -u

cd ~/projetos/maia-cerebro-hibrido || exit 1
python cerebro_py/ronda_maia.py "$@"
