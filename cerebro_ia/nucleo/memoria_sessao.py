import json
import os
import time

CAMINHO_MEMORIA = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "dados", "sessao_atual.json")
)


def carregar_sessao():
    if not os.path.isfile(CAMINHO_MEMORIA):
        return {"ultimo_tema": "", "ultima_intencao": "conversa", "historico": []}
    try:
        with open(CAMINHO_MEMORIA, "r", encoding="utf-8") as f:
            dados = json.load(f)
        if isinstance(dados, dict):
            dados.setdefault("ultimo_tema", "")
            dados.setdefault("ultima_intencao", "conversa")
            dados.setdefault("historico", [])
            return dados
    except Exception:
        pass
    return {"ultimo_tema": "", "ultima_intencao": "conversa", "historico": []}


def salvar_sessao(sessao):
    os.makedirs(os.path.dirname(CAMINHO_MEMORIA), exist_ok=True)
    with open(CAMINHO_MEMORIA, "w", encoding="utf-8") as f:
        json.dump(sessao, f, ensure_ascii=False, indent=2)


def registrar_turno(usuario_msg, tema="", intencao="conversa", resumo_resposta=""):
    sessao = carregar_sessao()
    if tema:
        sessao["ultimo_tema"] = tema.strip()
    if intencao:
        sessao["ultima_intencao"] = intencao.strip()

    sessao["historico"].append({
        "ts": int(time.time()),
        "usuario": (usuario_msg or "").strip(),
        "tema": sessao["ultimo_tema"],
        "intencao": sessao["ultima_intencao"],
        "resumo": (resumo_resposta or "")[:240],
    })
    sessao["historico"] = sessao["historico"][-12:]
    salvar_sessao(sessao)
    return sessao
