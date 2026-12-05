#!/usr/bin/env bash
set -e

cd ~/projetos/maia-cerebro-hibrido
python cerebro_py/ingestor_universal.py
./scripts/sincronizar_tudo.sh
python cerebro_py/resumo_diario_celular.py
python cerebro_py/gerador_banner_estudo.py "A Liahona, Livros e Ultimos Dias" "Estudo local independente no celular"
python cerebro_py/compilador_pdf_por_area.py "Liahona"
