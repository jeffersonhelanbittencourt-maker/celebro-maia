import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMG_DIR = os.path.join(BASE_DIR, "dados", "imagens_geradas")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "banner").strip().lower())
    return limpo.strip("_")[:45] or "banner"


def _ascii(texto):
    norm = unicodedata.normalize("NFD", str(texto or ""))
    sem = "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")
    return "".join(ch if 32 <= ord(ch) <= 126 else " " for ch in sem)


def gerar_banner(titulo, subtitulo="Biblioteca do Evangelho, A Liahona e Ultimos Dias"):
    os.makedirs(IMG_DIR, exist_ok=True)
    destino = os.path.join(IMG_DIR, f"banner_{_slug(titulo)}.png")

    try:
        from PIL import Image, ImageDraw, ImageFont

        w, h = 1280, 720
        img = Image.new("RGB", (w, h), (11, 16, 26))
        draw = ImageDraw.Draw(img)
        fonte = ImageFont.load_default()

        draw.rectangle([28, 28, w - 28, h - 28], outline=(72, 168, 255), width=4)
        draw.rectangle([28, 28, w - 28, 108], fill=(20, 34, 56))
        draw.text((64, 60), "MAIA - PAINEL VISUAL DE ESTUDO", fill=(110, 195, 255), font=fonte)

        y = 175
        for ln in textwrap.wrap(_ascii(titulo), width=36)[:5]:
            draw.text((64, y), ln, fill=(248, 250, 255), font=fonte)
            y += 38

        y += 24
        draw.line([64, y, w - 64, y], fill=(72, 168, 255), width=2)
        y += 28
        for ln in textwrap.wrap(_ascii(subtitulo), width=56)[:6]:
            draw.text((64, y), ln, fill=(195, 212, 236), font=fonte)
            y += 28

        draw.text((64, h - 72), "CEREBRO HIBRIDO LOCAL - PYTHON + GO + SQLITE", fill=(140, 168, 204), font=fonte)
        img.save(destino, format="PNG")
        return {"status": "banner_criado", "motor": "pillow", "arquivo": destino, "tamanho_bytes": os.path.getsize(destino)}
    except Exception:
        if shutil.which("magick"):
            subprocess.run(
                ["magick", "-size", "1280x720", "xc:#0b101a", "-fill", "#f8faff", "-annotate", "+64+190", _ascii(titulo)[:80], destino],
                check=False,
            )
            if os.path.isfile(destino):
                return {"status": "banner_criado", "motor": "imagemagick", "arquivo": destino, "tamanho_bytes": os.path.getsize(destino)}
        return {"status": "erro_banner", "arquivo": destino}


def main():
    args = sys.argv[1:]
    if not args:
        print('Uso: python cerebro_py/gerador_banner_estudo.py "Titulo do banner" ["Subtitulo"]')
        return
    if len(args) >= 2:
        print(json.dumps(gerar_banner(args[0], " ".join(args[1:])), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(gerar_banner(args[0]), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
