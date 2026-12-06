#!/usr/bin/env bash
set -u

cd ~/projetos/maia-cerebro-hibrido || exit 1

echo "=========================================="
echo "MAIA - PAINEL RAPIDO (SEM API EXTERNA)"
echo "=========================================="
echo "1) Conversa continua"
echo "2) Compositor / Transformador de texto"
echo "3) Busca inteligente + memoria"
echo "4) Conexao tematica (Escrituras / Liahona / Ultimos Dias)"
echo "5) Gerar imagem melhorada"
echo "6) Expandir lote de escrituras (ex.: 50)"
echo "7) Reindexar / Sincronizar tudo local"
echo "0) Sair"
echo "=========================================="
read -r -p "Escolha uma opcao: " op

case "$op" in
  1) ./scripts/conversar_maia.sh ;;
  2) ./scripts/compositor_maia.sh ;;
  3)
    read -r -p "Digite o termo de busca: " termo
    ./scripts/buscar_e_memorizar.sh "$termo"
    ;;
  4)
    read -r -p "Digite o tema para conectar: " tema
    python cerebro_py/conector_tematico_maia.py "$tema"
    ;;
  5)
    read -r -p "Titulo da imagem: " tit
    read -r -p "Subtitulo: " sub
    read -r -p "Estilo [escuro_neon/vidro_azulado/dourado_classico/calma_noturna]: " est
    python cerebro_py/gerador_imagem_melhorado.py "$tit" "$sub" "${est:-vidro_azulado}" "vertical"
    ;;
  6)
    read -r -p "Quantas entradas das escrituras gerar? " qtd
    ./scripts/expandir_escrituras.sh "${qtd:-50}"
    ;;
  7)
    python cerebro_py/ingestor_universal.py && ./scripts/sincronizar_tudo.sh
    ;;
  0) echo "Saindo do painel." ;;
  *) echo "Opcao invalida." ;;
esac
