#!/usr/bin/env bash
set -e

cd ~/projetos/maia-cerebro-hibrido
MSG="${1:-Atualizacao do cerebro MAIA}"

./scripts/sincronizar_tudo.sh
git add .
git commit -m "$MSG"
git push
