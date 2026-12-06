import json
import os
import sys
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def gerar_roteiro(tema, tipo="fala", limite=3):
    if not os.path.isfile(BASE_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "roteiro": ""}

    with open(BASE_JSON_PATH, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not isinstance(dados, list):
        return {"status": "formato_invalido", "roteiro": ""}

    t_norm = _normalizar(tema)
    palavras = [p for p in t_norm.split(" ") if len(p) >= 2]
    pontuados = []

    for it in dados:
        if not isinstance(it, dict):
            continue
        blob = _normalizar(
            f"{it.get('area', '')} {it.get('tema', '')} {it.get('referencia', '')} "
            f"{it.get('resumo_escritura', '')} {it.get('valor_principio', '')} "
            f"{it.get('ultimos_dias', '')}"
        )
        score = sum(1 for p in palavras if p in blob)
        if t_norm and t_norm in blob:
            score += 4
        if score > 0:
            pontuados.append((score, it))

    pontuados.sort(key=lambda x: x[0], reverse=True)
    selecionados = [it for _, it in pontuados[: max(1, int(limite))]]
    if not selecionados:
        selecionados = [it for it in dados[: max(1, int(limite))] if isinstance(it, dict)]

    titulo_tipo = {
        "fala": "ROTEIRO DE FALA / MENSAGEM",
        "aula": "ROTEIRO DE AULA / ESTUDO EM GRUPO",
        "devocional": "ROTEIRO DEVOCIONAL / LAR",
    }.get(_normalizar(tipo), "ROTEIRO DE ESTUDO")

    linhas = [
        f"{titulo_tipo} — {tema.upper()}",
        "=" * 46,
        "",
        "1. Abertura:",
        f"Começar de forma simples e acolhedora apresentando o tema '{tema}' e por que ele importa agora.",
        "",
        "2. Pontos principais de apoio:",
    ]

    for idx, it in enumerate(selecionados, 1):
        area = str(it.get("area") or "Acervo").strip()
        ref = str(it.get("referencia") or "").strip()
        prin = str(it.get("valor_principio") or "").strip()
        ud = str(it.get("ultimos_dias") or "").strip()
        linhas.append(f"  • Ponto {idx} [{area}] ({ref}): {it.get('tema', '')}")
        if prin:
            linhas.append(f"    Princípio: {prin}")
        if ud:
            linhas.append(f"    Últimos dias: {ud}")

    linhas.extend(
        [
            "",
            "3. Aplicação no dia a dia:",
            "Conectar a ideia central a uma atitude prática, concreta e possível de viver nesta semana.",
            "",
            "4. Fechamento:",
            "Encerrar com clareza, tranquilidade e convite à reflexão pessoal.",
        ]
    )

    return {
        "status": "roteiro_gerado",
        "tema": tema,
        "tipo": tipo,
        "roteiro": "\n".join(linhas),
    }


def main():
    tema = sys.argv[1] if len(sys.argv) > 1 else "fé, paz e preparo nos últimos dias"
    tipo = sys.argv[2] if len(sys.argv) > 2 else "fala"
    res = gerar_roteiro(tema, tipo=tipo)
    print(res.get("roteiro", json.dumps(res, ensure_ascii=False, indent=2)))


if __name__ == "__main__":
    main()
