import json
import os
import shutil
import subprocess
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from professor_hibrido import dar_aula  # noqa: E402
from voz_e_midia import preparar_pacote_midia  # noqa: E402


def falar_aula(consulta, reproduzir_audio=True):
    aula = dar_aula(consulta)
    midia = preparar_pacote_midia(aula)
    roteiro_path = midia.get("roteiro_arquivo", "")

    texto_fala = ""
    if roteiro_path and os.path.isfile(roteiro_path):
        with open(roteiro_path, "r", encoding="utf-8") as f:
            texto_fala = f.read().strip()
    if not texto_fala:
        texto_fala = str(aula.get("aula_texto", "")).strip()

    motor_usado = "nenhum_reprodutor"
    executado = False

    if reproduzir_audio and texto_fala:
        if shutil.which("termux-tts-speak"):
            try:
                subprocess.run(
                    ["termux-tts-speak", "-l", "pt-BR", texto_fala[:1800]],
                    check=False,
                    timeout=30,
                )
                motor_usado = "termux-tts-speak"
                executado = True
            except Exception:
                motor_usado = "termux-tts-speak_erro"
        elif shutil.which("espeak"):
            try:
                subprocess.run(
                    ["espeak", "-v", "pt-br", texto_fala[:1800]],
                    check=False,
                    timeout=30,
                )
                motor_usado = "espeak"
                executado = True
            except Exception:
                motor_usado = "espeak_erro"

    return {
        "status": "roteiro_pronto",
        "consulta": consulta,
        "roteiro_arquivo": roteiro_path,
        "motor_voz": motor_usado,
        "audio_disparado": executado,
        "caracteres_roteiro": len(texto_fala),
    }


def main():
    args = sys.argv[1:]
    sem_audio = False
    if "--sem-audio" in args:
        sem_audio = True
        args = [a for a in args if a != "--sem-audio"]

    consulta = " ".join(args).strip()
    if not consulta:
        print('Uso: python cerebro_py/motor_voz_termux.py [--sem-audio] "tema da aula"')
        return
    print(json.dumps(falar_aula(consulta, reproduzir_audio=not sem_audio), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
