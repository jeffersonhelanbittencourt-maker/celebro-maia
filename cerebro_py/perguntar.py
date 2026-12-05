import json
import os
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from professor_hibrido import dar_aula  # noqa: E402
from voz_e_midia import falar_no_termux, preparar_pacote_midia  # noqa: E402


def responder_pergunta(consulta, falar=False, como_json=False):
    aula = dar_aula(consulta)
    midia = preparar_pacote_midia(aula)

    if falar:
        status_fala = falar_no_termux(midia.get("roteiro_fala", ""))
    else:
        status_fala = {"falou": False, "motivo": "fala_desativada"}

    if como_json:
        print(
            json.dumps(
                {
                    "aula": aula,
                    "midia": midia,
                    "audio_status": status_fala,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    print("\n" + "=" * 60)
    print(f"CONSULTA: {aula.get('consulta', '')} (motor: {aula.get('motor', '')})")
    print("=" * 60)
    print(aula.get("aula_texto", ""))

    refs = aula.get("referencias") or []
    if refs:
        print("\n--- Referências ---")
        for r in refs:
            print(f"* {r}")

    discursos = aula.get("discursos") or []
    if discursos:
        print("\n--- Discursos e Conferência / Liahona ---")
        for d in discursos:
            print(f"* {d}")

    links = midia.get("links_oficiais_e_estudo") or []
    if links:
        print("\n--- Links de Estudo ---")
        for lk in links:
            print(f"* {lk}")

    videos = midia.get("videos_pt") or []
    if videos:
        print("\n--- Vídeos e Buscas em Português ---")
        for v in videos:
            print(f"* {v}")

    print("\n--- Áudio / Roteiro ---")
    print(f"* Roteiro salvo em: {midia.get('roteiro_arquivo', '')}")
    if falar:
        print(f"* Status da fala: {status_fala}")
    print("=" * 60 + "\n")


def main():
    args = sys.argv[1:]
    falar = "--falar" in args
    como_json = "--json" in args
    termos = [a for a in args if a not in ("--falar", "--json")]

    if termos:
        responder_pergunta(" ".join(termos), falar=falar, como_json=como_json)
        return

    print("MAIA Professor Híbrido pronto. Digite sua dúvida ou 'sair' para encerrar.")
    while True:
        try:
            entrada = input("\nPergunta > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando.")
            break

        if not entrada:
            continue
        if entrada.lower() in ("sair", "exit", "quit"):
            print("Até a próxima, Jeff!")
            break

        responder_pergunta(entrada, falar=falar, como_json=como_json)


if __name__ == "__main__":
    main()
