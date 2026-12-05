#!/usr/bin/env bash
set -u

cd ~/projetos/maia-cerebro-hibrido || exit 1
python cerebro_py/compositor_dinamico_maia.py "$@"
