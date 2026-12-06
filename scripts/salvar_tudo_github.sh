#!/usr/bin/env bash
set -u

cd ~/projetos/maia-cerebro-hibrido || exit 1
MSG="${1:-Atualizacao site MAIA e estrutura APK}"

if [ ! -d .git ]; then
  git init -b main
  git remote add origin https://github.com/jeffersonhelanbittencourt-maker/celebro-maia.git
fi

git add -A
git commit -m "$MSG" || true
git branch -M main
git push -u origin main
