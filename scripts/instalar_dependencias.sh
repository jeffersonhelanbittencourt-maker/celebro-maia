#!/usr/bin/env bash

set -u

PROJETO_DIR="$HOME/projetos/maia-cerebro-hibrido"
VENV_DIR="$PROJETO_DIR/.venv"

cd "$PROJETO_DIR" || exit 1

echo "=== 1. CRIANDO AMBIENTE VIRTUAL (.venv) ==="
if [ ! -d "$VENV_DIR" ]; then
  python -m venv --without-pip "$VENV_DIR" 2>/dev/null || python -m venv "$VENV_DIR" 2>/dev/null || true
fi

if [ -f "$VENV_DIR/bin/activate" ]; then
  # shellcheck disable=SC1091
  source "$VENV_DIR/bin/activate"
  echo "Ambiente virtual ativado: $VENV_DIR"
else
  echo "Aviso: venv padrao nao criou bin/activate; usando python do sistema."
fi

echo "=== 2. INSTALANDO PACOTES PYTHON (UM POR UM PARA NAO TRAVAR) ==="
PACOTES_PIP="pillow fpdf2 reportlab markdown pyyaml toml"
for pkg_py in $PACOTES_PIP; do
  echo "-> Tentando instalar: $pkg_py"
  python -m pip install --break-system-packages "$pkg_py" 2>/dev/null || \
  pip install --break-system-packages "$pkg_py" 2>/dev/null || \
  echo "   [AVISO] $pkg_py nao instalado via pip neste aparelho (fallback nativo do projeto ativo)."
done

echo "=== 3. CONFERINDO FERRAMENTAS NATIVAS DO TERMUX ==="
for cmd in git gh python go sqlite3 espeak magick pandoc ffmpeg jq; do
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "   [OK] $cmd disponivel"
  else
    echo "   [FALTA] $cmd"
  fi
done

echo "=== 4. CONFERINDO MODULOS PYTHON ==="
python -c '
for mod in ["PIL", "fpdf", "reportlab", "markdown", "yaml", "toml"]:
    try:
        __import__(mod)
        print(f"   [OK] modulo {mod}")
    except Exception:
        print(f"   [FALLBACK] modulo {mod} nao encontrado (usando alternativa interna)")
'
