import json
import os
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from editor_imagem_celular import criar_card_celular, editar_imagem  # noqa: E402
from gerador_pdf_visual_avancado import gerar_pdf_visual  # noqa: E402
from motor_voz_termux import falar_aula  # noqa: E402


def gerar_pacote_celular(tema, reproduzir_voz=False):
    card = criar_card_celular(tema, "Biblioteca do Evangelho, Liahona e Ultimos Dias", estilo="vidro_azulado")
    img_path = card.get("arquivo", "")
    editada = editar_imagem(img_path, brilho=1.06, contraste=1.1, largura=960) if img_path else {}
    img_final = editada.get("saida") or img_path
    pdf_info = gerar_pdf_visual(tema, caminho_imagem=img_final)
    voz_info = falar_aula(tema, reproduzir_audio=reproduzir_voz)

    return {
        "status": "pacote_celular_concluido",
        "tema": tema,
        "card_original": card,
        "imagem_editada": editada,
        "pdf_visual": pdf_info,
        "voz": voz_info,
    }


def main():
    args = sys.argv[1:]
    falar_agora = False
    if "--falar" in args:
        falar_agora = True
        args = [a for a in args if a != "--falar"]

    tema = " ".join(args).strip() or "a liahona paz de cristo e ultimos dias"
    print(json.dumps(gerar_pacote_celular(tema, reproduzir_voz=falar_agora), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
