#!/usr/bin/env bash
set -u

PROJETO_DIR="$HOME/projetos/maia-cerebro-hibrido"
cd "$PROJETO_DIR" || exit 1

echo "=========================================================="
echo "1. ATUALIZANDO CEREBRO E SINCRONIZANDO BASE"
echo "=========================================================="
if [ -f "cerebro_py/ingestor_universal.py" ]; then
  python cerebro_py/ingestor_universal.py || true
fi
if [ -x "scripts/sincronizar_tudo.sh" ]; then
  ./scripts/sincronizar_tudo.sh || true
fi

echo ""
echo "=========================================================="
echo "2. GERANDO MANIFESTO GERAL DE ARQUIVOS"
echo "=========================================================="
python cerebro_py/manifesto_arquivos_github.py || true

echo ""
echo "=========================================================="
echo "3. CRIANDO BACKUP COMPACTO LOCAL ANTES DO PUSH"
echo "=========================================================="
mkdir -p dados/backups
STAMP="$(date +%Y%m%d_%H%M%S)"
ARQ_BACKUP="dados/backups/backup_cerebro_maia_${STAMP}.tar.gz"
tar --exclude='.git' --exclude='.venv' --exclude='__pycache__' --exclude='dados/backups/*.tar.gz' -czf "$ARQ_BACKUP" . 2>/dev/null || true
if [ -f "$ARQ_BACKUP" ]; then
  echo "Backup local salvo em: $ARQ_BACKUP"
fi

echo ""
echo "=========================================================="
echo "4. VERIFICANDO GIT E ENVIANDO TODOS OS ARQUIVOS AO GITHUB"
echo "=========================================================="
if [ ! -d ".git" ]; then
  echo "Erro: pasta .git nao encontrada em $PROJETO_DIR"
  exit 1
fi

git status -s
git add -A

MENSAGEM="${1:-Salvamento geral completo do cerebro MAIA ate o momento}"

if git diff --cached --quiet; then
  echo "Nenhuma mudanca nova em staging para commitar."
else
  git commit -m "$MENSAGEM" || true
fi

RAMA_ATUAL="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo main)"
echo "Enviando para origin/$RAMA_ATUAL ..."
git push -u origin "$RAMA_ATUAL" || git push || true

echo ""
echo "=========================================================="
echo "5. CONFERENCIA FINAL DO REPOSITORIO"
echo "=========================================================="
git status -s
git log -n 3 --oneline || true
