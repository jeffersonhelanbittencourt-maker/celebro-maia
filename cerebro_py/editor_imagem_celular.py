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
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "imagem").strip().lower())
    return limpo.strip("_")[:45] or "imagem"


def _ascii(texto):
    norm = unicodedata.normalize("NFD", str(texto or ""))
    sem = "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")
    return "".join(ch if 32 <= ord(ch) <= 126 else " " for ch in sem)


def criar_card_celular(titulo, detalhe="", estilo="escuro_neon"):
    os.makedirs(IMG_DIR, exist_ok=True)
    caminho = os.path.join(IMG_DIR, f"card_{_slug(titulo)}.png")

    try:
        from PIL import Image, ImageDraw, ImageFont

        w, h = 1080, 1350
        if estilo == "vidro_azulado":
            fundo = (16, 26, 42)
            borda = (90, 185, 255)
            faixa = (26, 44, 70)
        else:
            fundo = (12, 14, 22)
            borda = (64, 156, 255)
            faixa = (22, 28, 44)

        img = Image.new("RGB", (w, h), fundo)
        draw = ImageDraw.Draw(img)
        fonte = ImageFont.load_default()

        draw.rectangle([36, 36, w - 36, h - 36], outline=borda, width=4)
        draw.rectangle([36, 36, w - 36, 125], fill=faixa)
        draw.text((70, 72), "MAIA - CEREBRO DE ESTUDO (CELULAR)", fill=borda, font=fonte)

        y = 200
        for ln in textwrap.wrap(_ascii(titulo), width=30)[:6]:
            draw.text((70, y), ln, fill=(245, 248, 255), font=fonte)
            y += 38

        if detalhe:
            y += 28
            draw.line([70, y, w - 70, y], fill=borda, width=2)
            y += 28
            for ln in textwrap.wrap(_ascii(detalhe), width=42)[:16]:
                draw.text((70, y), ln, fill=(200, 214, 238), font=fonte)
                y += 26

        draw.text((70, h - 85), "GERADO NO CEREBRO MAIA - BIBLIOTECA DO EVANGELHO E ULTIMOS DIAS", fill=(145, 170, 205), font=fonte)
        img.save(caminho, format="PNG")
        return {"status": "card_criado", "motor": "pillow", "arquivo": caminho, "tamanho_bytes": os.path.getsize(caminho)}
    except Exception:
        if shutil.which("magick"):
            subprocess.run(
                ["magick", "-size", "1080x1350", "xc:#0e121c", "-fill", "#f5f8ff", "-annotate", "+70+220", _ascii(titulo)[:80], caminho],
                check=False,
            )
            if os.path.isfile(caminho):
                return {"status": "card_criado", "motor": "imagemagick", "arquivo": caminho, "tamanho_bytes": os.path.getsize(caminho)}
        return {"status": "erro_criar_card", "arquivo": caminho}


def editar_imagem(caminho_entrada, brilho=1.0, contraste=1.0, largura=0):
    if not caminho_entrada or not os.path.isfile(caminho_entrada):
        return {"status": "arquivo_nao_encontrado", "caminho": caminho_entrada}

    os.makedirs(IMG_DIR, exist_ok=True)
    base_nome = os.path.splitext(os.path.basename(caminho_entrada))[0]
    saida = os.path.join(IMG_DIR, f"{_slug(base_nome)}_editada.png")

    try:
        from PIL import Image, ImageEnhance

        img = Image.open(caminho_entrada).convert("RGB")
        if float(brilho) != 1.0:
            img = ImageEnhance.Brightness(img).enhance(float(brilho))
        if float(contraste) != 1.0:
            img = ImageEnhance.Contrast(img).enhance(float(contraste))
        if int(largura or 0) > 0:
            w_atual, h_atual = img.size
            nova_w = int(largura)
            nova_h = max(1, int(h_atual * (nova_w / max(1, w_atual))))
            img = img.resize((nova_w, nova_h))

        img.save(saida, format="PNG")
        return {
            "status": "imagem_editada",
            "motor": "pillow",
            "entrada": caminho_entrada,
            "saida": saida,
            "tamanho_bytes": os.path.getsize(saida),
        }
    except Exception:
        if shutil.which("magick"):
            cmd = ["magick", caminho_entrada]
            if int(largura or 0) > 0:
                cmd.extend(["-resize", f"{int(largura)}x"])
            cmd.append(saida)
            subprocess.run(cmd, check=False)
            if os.path.isfile(saida):
                return {"status": "imagem_editada", "motor": "imagemagick", "entrada": caminho_entrada, "saida": saida, "tamanho_bytes": os.path.getsize(saida)}
        return {"status": "erro_editar_imagem", "entrada": caminho_entrada}


def main():
    args = sys.argv[1:]
    if not args:
        print('Uso: python cerebro_py/editor_imagem_celular.py criar "Titulo" "Detalhe" [estilo] | editar <arquivo> [brilho] [contraste] [largura]')
        return

    acao = args[0].lower()
    if acao == "criar":
        titulo = args[1] if len(args) > 1 else "Estudo MAIA"
        detalhe = args[2] if len(args) > 2 else ""
        estilo = args[3] if len(args) > 3 else "escuro_neon"
        print(json.dumps(criar_card_celular(titulo, detalhe, estilo), ensure_ascii=False, indent=2))
        return

    if acao == "editar":
        arq = args[1] if len(args) > 1 else ""
        brilho = float(args[2]) if len(args) > 2 else 1.08
        contraste = float(args[3]) if len(args) > 3 else 1.12
        largura = int(args[4]) if len(args) > 4 else 900
        print(json.dumps(editar_imagem(arq, brilho=brilho, contraste=contraste, largura=largura), ensure_ascii=False, indent=2))
        return

    print(json.dumps(criar_card_celular(" ".join(args), ""), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
