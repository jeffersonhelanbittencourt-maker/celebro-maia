import json
import os
import re
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMG_DIR = os.path.join(BASE_DIR, "dados", "imagens_geradas")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "filtro").strip().lower())
    return limpo.strip("_")[:45] or "filtro"


def aplicar_filtro(caminho_imagem, modo="cinza"):
    if not caminho_imagem or not os.path.isfile(caminho_imagem):
        return {"status": "arquivo_nao_encontrado", "caminho": caminho_imagem}

    os.makedirs(IMG_DIR, exist_ok=True)
    base = os.path.splitext(os.path.basename(caminho_imagem))[0]
    destino = os.path.join(IMG_DIR, f"{_slug(base)}_{_slug(modo)}.png")

    try:
        from PIL import Image, ImageOps

        img = Image.open(caminho_imagem).convert("RGB")
        modo_norm = str(modo or "cinza").strip().lower()

        if modo_norm in ("cinza", "pb", "preto_e_branco"):
            img = ImageOps.grayscale(img).convert("RGB")
        elif modo_norm in ("espelhar", "espelhar_horizontal", "flip_h"):
            img = ImageOps.mirror(img)
        elif modo_norm in ("espelhar_vertical", "flip_v"):
            img = ImageOps.flip(img)
        elif modo_norm in ("quadrado", "quadrado_1080", "1080"):
            img = ImageOps.fit(img, (1080, 1080))
        else:
            img = ImageOps.autocontrast(img)

        img.save(destino, format="PNG")
        return {
            "status": "filtro_aplicado",
            "modo": modo_norm,
            "entrada": caminho_imagem,
            "saida": destino,
            "tamanho_bytes": os.path.getsize(destino),
        }
    except Exception as exc:
        return {"status": "erro_filtro", "erro": str(exc)}


def main():
    args = sys.argv[1:]
    if not args:
        print('Uso: python cerebro_py/filtros_avancados_imagem.py <imagem.png> [cinza|espelhar_horizontal|espelhar_vertical|quadrado_1080]')
        return
    modo = args[1] if len(args) > 1 else "cinza"
    print(json.dumps(aplicar_filtro(args[0], modo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
