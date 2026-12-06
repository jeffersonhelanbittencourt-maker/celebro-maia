import json
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CEREBRO_PY = os.path.join(BASE_DIR, "cerebro_py")
if CEREBRO_PY not in sys.path:
    sys.path.insert(0, CEREBRO_PY)

from compositor_dinamico_maia import processar_pedido  # noqa: E402
from refazer_mensagem_maia import refazer_mensagem  # noqa: E402


def processar_mensagem_whatsapp(mensagem_recebida, modo="auto", contexto="igreja", tom="acolhedor"):
    texto = str(mensagem_recebida or "").strip()
    if not texto:
        return {
            "status": "mensagem_vazia",
            "resposta_whatsapp": "Recebi uma mensagem vazia. Como posso ajudar por aqui?",
        }

    if modo == "refazer" or texto.lower().startswith(("refaz:", "melhora:", "mensagem:")):
        rascunho = texto.split(":", 1)[1].strip() if ":" in texto else texto
        res = refazer_mensagem(rascunho, contexto=contexto, tom=tom)
        return {
            "status": "whatsapp_mensagem_refeita",
            "resposta_whatsapp": res.get("mensagem_pronta", ""),
            "aviso_duvida": res.get("aviso_duvida", ""),
        }

    resp = processar_pedido(texto)
    return {
        "status": "whatsapp_resposta_gerada",
        "resposta_whatsapp": resp,
    }


def main():
    if len(sys.argv) < 2:
        print('Uso: python integracoes_whatsapp/whatsapp_bridge_maia.py "mensagem aqui" [auto|refazer]')
        return
    msg = sys.argv[1]
    modo = sys.argv[2] if len(sys.argv) > 2 else "auto"
    print(json.dumps(processar_mensagem_whatsapp(msg, modo=modo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
