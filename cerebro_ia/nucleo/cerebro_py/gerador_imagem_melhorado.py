import glob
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

PALETAS = {
    "escuro_neon": {
        "topo": (10, 14, 26),
        "base": (22, 16, 42),
        "painel": (24, 32, 54),
        "acento": (56, 189, 248),
        "titulo": (248, 250, 252),
        "texto": (203, 213, 225),
        "rodape": (125, 211, 252),
    },
    "vidro_azulado": {
        "topo": (11, 24, 42),
        "base": (14, 42, 68),
        "painel": (21, 52, 82),
        "acento": (103, 232, 249),
        "titulo": (240, 249, 255),
        "texto": (186, 230, 253),
        "rodape": (125, 211, 252),
    },
    "dourado_classico": {
        "topo": (24, 18, 12),
        "base": (42, 28, 14),
        "painel": (54, 37, 19),
        "acento": (251, 191, 36),
        "titulo": (255, 251, 235),
        "texto": (253, 230, 138),
        "rodape": (245, 158, 11),
    },
    "calma_noturna": {
        "topo": (12, 20, 24),
        "base": (16, 34, 38),
        "painel": (22, 46, 50),
        "acento": (52, 211, 153),
        "titulo": (236, 253, 245),
        "texto": (167, 243, 208),
        "rodape": (110, 231, 183),
    },
}


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "imagem_maia").strip().lower())
    return limpo.strip("_")[:45] or "imagem_maia"


def _ascii_seguro(texto):
    norm = unicodedata.normalize("NFD", str(texto or ""))
    sem = "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")
    return "".join(ch if 32 <= ord(ch) <= 126 else " " for ch in sem)


def _achar_fonte_ttf(tamanho):
    candidatos = [
        "/system/fonts/Roboto-Regular.ttf",
        "/system/fonts/DroidSans.ttf",
        "/system/fonts/NotoSans-Regular.ttf",
        "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf",
    ]
    candidatos.extend(sorted(glob.glob("/system/fonts/*.ttf"))[:5])
    candidatos.extend(sorted(glob.glob("/data/data/com.termux/files/usr/share/fonts/**/*.ttf", recursive=True))[:5])

    for caminho in candidatos:
        if caminho and os.path.isfile(caminho):
            try:
                from PIL import ImageFont
                return ImageFont.truetype(caminho, tamanho)
            except Exception:
                continue

    from PIL import ImageFont
    return ImageFont.load_default()


def _criar_gradiente(w, h, cor_topo, cor_base):
    from PIL import Image
    img = Image.new("RGB", (w, h), cor_topo)
    px = img.load()
    denom = max(1, h - 1)
    for y in range(h):
        fator = y / denom
        r = int(cor_topo[0] + (cor_base[0] - cor_topo[0]) * fator)
        g = int(cor_topo[1] + (cor_base[1] - cor_topo[1]) * fator)
        b = int(cor_topo[2] + (cor_base[2] - cor_topo[2]) * fator)
        for x in range(w):
            px[x, y] = (r, g, b)
    return img


def gerar_imagem_melhorada(titulo, subtitulo="", estilo="escuro_neon", formato="vertical"):
    os.makedirs(IMG_DIR, exist_ok=True)
    paleta = PALETAS.get(estilo, PALETAS["escuro_neon"])

    if formato == "horizontal":
        w, h = 1280, 720
    elif formato == "stories":
        w, h = 1080, 1920
    else:
        w, h = 1080, 1350

    destino = os.path.join(IMG_DIR, f"arte_{_slug(titulo)}_{_slug(formato)}.png")

    try:
        from PIL import ImageDraw

        img = _criar_gradiente(w, h, paleta["topo"], paleta["base"])
        draw = ImageDraw.Draw(img)

        margem = 44
        draw.rounded_rectangle(
            [margem, margem, w - margem, h - margem],
            radius=28,
            outline=paleta["acento"],
            width=4,
            fill=paleta["painel"],
        )

        # Faixa superior interna
        draw.rounded_rectangle(
            [margem + 20, margem + 20, w - margem - 20, margem + 92],
            radius=18,
            fill=paleta["topo"],
            outline=paleta["acento"],
            width=2,
        )

        fonte_tag = _achar_fonte_ttf(22)
        fonte_tit = _achar_fonte_ttf(42)
        fonte_sub = _achar_fonte_ttf(28)
        fonte_rod = _achar_fonte_ttf(20)

        draw.text(
            (margem + 42, margem + 42),
            "MAIA // ESTUDO VISUAL NO CELULAR",
            fill=paleta["acento"],
            font=fonte_tag,
        )

        y_atual = margem + 135
        largura_util = w - (margem * 2) - 84
        cols_tit = max(18, int(largura_util / 22))

        for linha in textwrap.wrap(_ascii_seguro(titulo), width=cols_tit)[:6]:
            draw.text((margem + 42, y_atual), linha, fill=paleta["titulo"], font=fonte_tit)
            y_atual += 54

        if subtitulo:
            y_atual += 18
            draw.line(
                [margem + 42, y_atual, w - margem - 42, y_atual],
                fill=paleta["acento"],
                width=3,
            )
            y_atual += 28
            cols_sub = max(24, int(largura_util / 15))
            for linha in textwrap.wrap(_ascii_seguro(subtitulo), width=cols_sub)[:12]:
                draw.text((margem + 42, y_atual), linha, fill=paleta["texto"], font=fonte_sub)
                y_atual += 38

        draw.text(
            (margem + 42, h - margem - 56),
            f"Estilo: {estilo}  |  Formato: {formato}  |  Cerebro MAIA Local",
            fill=paleta["rodape"],
            font=fonte_rod,
        )

        img.save(destino, format="PNG", optimize=True)
        return {
            "status": "imagem_melhorada_criada",
            "motor": "pillow_gradiente",
            "estilo": estilo,
            "formato": formato,
            "arquivo": destino,
            "tamanho_bytes": os.path.getsize(destino),
        }
    except Exception:
        if shutil.which("magick"):
            subprocess.run(
                [
                    "magick",
                    "-size",
                    f"{w}x{h}",
                    f"gradient:#0d1322-#1b263b",
                    "-fill",
                    "#f8fafc",
                    "-annotate",
                    "+70+180",
                    _ascii_seguro(titulo)[:90],
                    destino,
                ],
                check=False,
            )
            if os.path.isfile(destino):
                return {
                    "status": "imagem_melhorada_criada",
                    "motor": "imagemagick",
                    "arquivo": destino,
                    "tamanho_bytes": os.path.getsize(destino),
                }
        return {"status": "erro_gerar_imagem_melhorada", "arquivo": destino}


def main():
    args = sys.argv[1:]
    if not args:
        print(
            'Uso: python cerebro_py/gerador_imagem_melhorado.py "Titulo" "Subtitulo" '
            '[escuro_neon|vidro_azulado|dourado_classico|calma_noturna] [vertical|horizontal|stories]'
        )
        return

    titulo = args[0]
    subtitulo = args[1] if len(args) > 1 else "Biblioteca do Evangelho, A Liahona e Ultimos Dias"
    estilo = args[2] if len(args) > 2 else "vidro_azulado"
    formato = args[3] if len(args) > 3 else "vertical"
    print(json.dumps(gerar_imagem_melhorada(titulo, subtitulo, estilo, formato), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
