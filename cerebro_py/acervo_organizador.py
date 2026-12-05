import json
import os
import unicodedata

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MEMORIA_JSON_PATH = os.path.join(BASE_DIR, "base_cerebro.json")
ACERVO_DIR = os.path.join(BASE_DIR, "backend", "app", "acervo")

PASTAS_ACERVO = [
    "livro_de_mormon",
    "velho_testamento",
    "novo_testamento",
    "perola_de_grande_valor",
    "doutrina_e_convenios",
    "liahona",
    "hinos",
    "outros_assuntos",
    "ultimos_dias",
]


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())


def detectar_subpasta_acervo(item):
    area = _normalizar(item.get("area", ""))
    ref = _normalizar(item.get("referencia", ""))
    tema = _normalizar(item.get("tema", ""))
    assuntos = _normalizar(item.get("assuntos", ""))
    texto = f"{area} {ref} {tema} {assuntos}"

    if "ultimos dias" in texto or str(item.get("id", "")).upper().startswith("UD-"):
        return "ultimos_dias"
    if any(k in texto for k in ("liahona", "conferencia geral", "discurso")):
        return "liahona"
    if any(k in texto for k in ("hino", "hinos", "musica")):
        return "hinos"
    if any(k in texto for k in ("doutrina e convenios", "d&c", "dc ")):
        return "doutrina_e_convenios"
    if any(k in texto for k in ("perola de grande valor", "moises", "abraao", "jose smith")):
        return "perola_de_grande_valor"
    if any(
        k in texto
        for k in (
            "nefi",
            "jaco",
            "enos",
            "jarom",
            "omni",
            "mosias",
            "alma",
            "helama",
            "mormon",
            "eter",
            "moroni",
            "livro de mormon",
        )
    ):
        return "livro_de_mormon"
    if any(
        k in texto
        for k in (
            "mateus",
            "marcos",
            "lucas",
            "joao",
            "atos",
            "romanos",
            "corintios",
            "galatas",
            "efesios",
            "filipenses",
            "colossenses",
            "tessalonicenses",
            "timoteo",
            "tito",
            "filemom",
            "hebreus",
            "tiago",
            "pedro",
            "judas",
            "apocalipse",
        )
    ):
        return "novo_testamento"
    if any(
        k in texto
        for k in (
            "genesis",
            "exodo",
            "levitico",
            "numeros",
            "deuteronomio",
            "josue",
            "juizes",
            "rute",
            "samuel",
            "reis",
            "cronicas",
            "esdras",
            "neemias",
            "ester",
            "jo",
            "salmos",
            "proverbios",
            "eclesiastes",
            "cantares",
            "isaias",
            "jeremias",
            "lamentacoes",
            "ezequiel",
            "daniel",
            "oseias",
            "joel",
            "amos",
            "obadias",
            "jonas",
            "miqueias",
            "naum",
            "habacuque",
            "sofonias",
            "ageu",
            "zacarias",
            "malaquias",
        )
    ):
        return "velho_testamento"
    return "outros_assuntos"


def distribuir_acervo():
    for pasta in PASTAS_ACERVO:
        os.makedirs(os.path.join(ACERVO_DIR, pasta), exist_ok=True)

    if not os.path.exists(MEMORIA_JSON_PATH):
        return {"status": "base_cerebro_nao_encontrada", "contagem": {}}

    with open(MEMORIA_JSON_PATH, "r", encoding="utf-8") as f:
        itens = json.load(f)

    grupos = {pasta: [] for pasta in PASTAS_ACERVO}
    if isinstance(itens, list):
        for item in itens:
            pasta = detectar_subpasta_acervo(item)
            grupos.setdefault(pasta, []).append(item)

    contagem = {}
    for pasta, lista_itens in grupos.items():
        destino = os.path.join(ACERVO_DIR, pasta, "indice_itens.json")
        with open(destino, "w", encoding="utf-8") as out:
            json.dump(lista_itens, out, ensure_ascii=False, indent=2)
        contagem[pasta] = len(lista_itens)

    return {"status": "acervo_organizado", "contagem": contagem}


if __name__ == "__main__":
    print(json.dumps(distribuir_acervo(), ensure_ascii=False, indent=2))
