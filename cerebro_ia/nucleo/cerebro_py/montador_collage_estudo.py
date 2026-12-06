import json
import os
import re
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMG_DIR = os.path.join(BASE_DIR, "dados", "imagens_geradas")


def _slug(texto):
    limpo = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(texto or "collage").strip().lower())
    return limpo.strip("_")[:45] or "collage"


def montar_collage_vertical(img_a, img_b, nome_saida="estudo"):
    if not os.path.isfile(img_a) or not os.path.isfile(img_b):
        return {
            "status": "imagens_insuficientes",
            "img_a": img_a,
            "img_b": img_b,
        }

    os.makedirs(IMG_DIR, exist_ok=True)
    destino = os.path.join(IMG_DIR, f"collage_{_slug(nome_saida)}.png")

    try:
        from PIL import Image

        a = Image.open(img_a).convert("RGB")
        b = Image.open(img_b).convert("RGB")

        largura_alvo = 1080
        ha = max(1, int(a.height * (largura_alvo / max(1, a.width))))
        hb = max(1, int(b.height * (largura_alvo / max(1, b.width))))

        a_res = a.resize((largura_alvo, ha))
        b_res = b.resize((largura_alvo, hb))

        tela = Image.new("RGB", (largura_alvo, ha + hb + 20), (12, 14, 22))
        tela.paste(a_res, (0, 0))
        tela.paste(b_res, (0, ha + 20))
        tela.save(destino, format="PNG")

        return {
            "status": "collage_criada",
            "arquivo": destino,
            "largura": largura_alvo,
            "altura": ha + hb + 20,
            "tamanho_bytes": os.path.getsize(destino),
        }
    except Exception as exc:
        return {"status": "erro_collage", "erro": str(exc)}


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print('Uso: python cerebro_py/montador_collage_estudo.py <img1.png> <img2.png> [nome_saida]')
        return
    nome = args[2] if len(args) > 2 else "estudo"
    print(json.dumps(montar_collage_vertical(args[0], args[1], nome), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
