#!/usr/bin/env bash
set -e

cd ~/projetos/maia-cerebro-hibrido
python cerebro_py/ingestor_universal.py
./scripts/sincronizar_tudo.sh
python cerebro_py/auditor_lacunas_acervo.py
python cerebro_py/gerador_plano_encache_site.py
