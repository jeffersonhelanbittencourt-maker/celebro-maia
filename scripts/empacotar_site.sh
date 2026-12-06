#!/usr/bin/env bash
set -u

RAIZ="$HOME/projetos/maia-cerebro-hibrido"
DESTINO="$RAIZ/site_pronto"

rm -rf "$DESTINO"
mkdir -p "$DESTINO"
cp -r "$RAIZ/app_web/"* "$DESTINO/"

if [ -f "$RAIZ/cerebro_ia/dados/base_cerebro.json" ]; then
  cp "$RAIZ/cerebro_ia/dados/base_cerebro.json" "$DESTINO/base_cerebro.json"
  echo "Base incluída em site_pronto/base_cerebro.json"
fi

echo "Pacote portátil criado em: $DESTINO"
ls -la "$DESTINO"
