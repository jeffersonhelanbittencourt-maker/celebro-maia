import os
import shutil
import subprocess
import urllib.parse

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AUDIO_OUT_DIR = os.path.join(BASE_DIR, "dados", "audio_roteiros")


def gerar_links_estudo(tema, referencia):
    consulta_base = f"{tema} {referencia}".strip()
    q_encoded = urllib.parse.quote(consulta_base)
    q_pt_video = urllib.parse.quote(f"{consulta_base} portugues conferencia geral liahona")

    return {
        "biblioteca_evangelho_busca": (
            f"https://www.churchofjesuschrist.org/study/search?lang=por&query={q_encoded}"
        ),
        "youtube_portugues_busca": (
            f"https://www.youtube.com/results?search_query={q_pt_video}"
        ),
    }


def preparar_pacote_midia(aula_dict):
    tema = aula_dict.get("consulta", "") or "estudo do evangelho"
    refs = aula_dict.get("referencias", [])
    ref_principal = refs[0] if refs else ""

    links_gerados = gerar_links_estudo(tema, ref_principal)
    links_finais = list(dict.fromkeys((aula_dict.get("links") or []) + list(links_gerados.values())))
    videos_finais = list(dict.fromkeys((aula_dict.get("videos_pt") or []) + [links_gerados["youtube_portugues_busca"]]))

    texto_aula = aula_dict.get("aula_texto", "")
    roteiro_fala = texto_aula.replace("\n\n", ". ").replace("\n", " ").strip()

    os.makedirs(AUDIO_OUT_DIR, exist_ok=True)
    arquivo_id = str(aula_dict.get("id_principal") or "aula_atual").replace("/", "_")
    roteiro_path = os.path.join(AUDIO_OUT_DIR, f"{arquivo_id}_roteiro.txt")

    with open(roteiro_path, "w", encoding="utf-8") as f:
        f.write(roteiro_fala + "\n")

    tts_disponivel = shutil.which("termux-tts-speak") is not None

    return {
        "roteiro_arquivo": roteiro_path,
        "roteiro_fala": roteiro_fala,
        "tts_termux_disponivel": tts_disponivel,
        "links_oficiais_e_estudo": links_finais,
        "videos_pt": videos_finais,
    }


def falar_no_termux(texto, rate=1.0, pitch=1.0):
    if not texto or not str(texto).strip():
        return {"falou": False, "motivo": "texto_vazio"}

    if shutil.which("termux-tts-speak") is None:
        return {
            "falou": False,
            "motivo": "termux-tts-speak_nao_encontrado",
            "dica": "Instale Termux:API e o pacote termux-api se quiser fala nativa por voz.",
        }

    try:
        subprocess.run(
            [
                "termux-tts-speak",
                "-l",
                "pt-BR",
                "-r",
                str(rate),
                "-p",
                str(pitch),
                str(texto),
            ],
            check=False,
            timeout=60,
        )
        return {"falou": True, "idioma": "pt-BR"}
    except Exception as exc:
        return {"falou": False, "motivo": str(exc)}
