#!/usr/bin/env bash
set -u

RAIZ="$HOME/projetos/maia-cerebro-hibrido"
CEREBRO="$RAIZ/cerebro_ia"

mkdir -p \
  "$CEREBRO/nucleo" \
  "$CEREBRO/ronda" \
  "$CEREBRO/musicas" \
  "$CEREBRO/pdfs" \
  "$CEREBRO/motor_go" \
  "$CEREBRO/dados"

mover_se_existir() {
  local origem="$1"
  local destino="$2"
  if [ -e "$origem" ]; then
    mv "$origem" "$destino"
    echo "Movido: $origem -> $destino"
  fi
}

# Arquivos e módulos soltos ou antigos do cérebro
mover_se_existir "$RAIZ/base_cerebro.json" "$CEREBRO/dados/base_cerebro.json"
mover_se_existir "$RAIZ/cerebro.db" "$CEREBRO/dados/cerebro.db"
mover_se_existir "$RAIZ/cerebro_py" "$CEREBRO/nucleo/cerebro_py"
mover_se_existir "$RAIZ/motor_go" "$CEREBRO/motor_go/codigo"

if [ -d "$RAIZ/dados" ]; then
  for item in "$RAIZ/dados"/*; do
    [ -e "$item" ] || continue
    nome="$(basename "$item")"
    case "$nome" in
      *ronda*|*Ronda*)
        mv "$item" "$CEREBRO/ronda/$nome"
        echo "Movido para ronda: $nome"
        ;;
      *musica*|*hino*|*audio*)
        mv "$item" "$CEREBRO/musicas/$nome"
        echo "Movido para musicas: $nome"
        ;;
      *pdf*|*PDF*|*manual*)
        mv "$item" "$CEREBRO/pdfs/$nome"
        echo "Movido para pdfs: $nome"
        ;;
      exportacoes_pdf)
        : ;;
      *)
        mv "$item" "$CEREBRO/dados/$nome"
        echo "Movido para dados: $nome"
        ;;
    esac
  done
  rmdir "$RAIZ/dados" 2>/dev/null || true
fi

cat << 'EOFMD' > "$CEREBRO/README_CEREBRO.md"
# Pasta Própria do Cérebro da IA (`cerebro_ia/`)

Esta pasta reúne exclusivamente os componentes do cérebro da MAIA, separados do site (`app_web/`), do APK (`apk_android/`) e dos scripts da raiz (`scripts/`):

- `nucleo/` — módulos Python do cérebro (`cerebro_py/`).
- `ronda/` — registros e rotinas dedicadas à Ronda.
- `musicas/` — arquivos e dados ligados a músicas, hinos e áudios.
- `pdfs/` — PDFs de estudo e manuais importados.
- `motor_go/` — busca rápida em Go.
- `dados/` — bases (`base_cerebro.json`, `cerebro.db`) e importações gerais.
EOFMD

echo "--- Estrutura atual da raiz ---"
ls -la "$RAIZ"
echo "--- Estrutura dentro de cerebro_ia ---"
ls -la "$CEREBRO"
