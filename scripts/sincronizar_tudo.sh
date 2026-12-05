#!/usr/bin/env bash
set -e

cd ~/projetos/maia-cerebro-hibrido
python cerebro_py/cli_maia.py validar
python cerebro_py/cli_maia.py sincronizar
python cerebro_py/cli_maia.py organizar
python cerebro_py/exportador_csv.py
python cerebro_py/gerador_pdf_catalogo.py
python cerebro_py/auditor_integridade.py
