import json
import os
import sqlite3
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CAMINHOS_PYTHON = [
    RAIZ,
    os.path.join(RAIZ, "cerebro_ia"),
    os.path.join(RAIZ, "cerebro_ia", "nucleo"),
]
for p in CAMINHOS_PYTHON:
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

ok = 0
falhas = 0


def check(condicao, titulo, detalhe=""):
    global ok, falhas
    if condicao:
        ok += 1
        print(f"[OK] {titulo}" + (f" — {detalhe}" if detalhe else ""))
    else:
        falhas += 1
        print(f"[FALHA] {titulo}" + (f" — {detalhe}" if detalhe else ""))


print("=== TESTE REAL DO PROJETO MAIA ===\n")

# 1. Estrutura de pastas e arquivos principais
arquivos_chave = [
    "cerebro_ia/dados/base_cerebro.json",
    "cerebro_ia/dados/cerebro.db",
    "app_web/index.html",
    "app_web/app.js",
    "app_web/base_embutida.js",
    "site_pronto/index.html",
]
for rel in arquivos_chave:
    caminho = os.path.join(RAIZ, rel)
    check(os.path.isfile(caminho), f"Arquivo presente: {rel}")

# 2. Base JSON e SQLite
json_path = os.path.join(RAIZ, "cerebro_ia/dados/base_cerebro.json")
if os.path.isfile(json_path):
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            dados = json.load(f)
        check(isinstance(dados, list), "JSON da base válido", f"{len(dados)} registro(s)")
    except Exception as e:
        check(False, "Leitura do JSON da base", str(e))

db_path = os.path.join(RAIZ, "cerebro_ia/dados/cerebro.db")
if os.path.isfile(db_path):
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tabelas = [r[0] for r in cur.fetchall()]
        conn.close()
        check(len(tabelas) > 0, "SQLite acessível", f"tabelas: {', '.join(tabelas[:5])}")
    except Exception as e:
        check(False, "Acesso ao SQLite", str(e))

# 3. Teste funcional dos módulos de inteligência
modulos_teste = [
    ("raciocinio_maia", "sintetizar_tema", ("fé e paz", "curto", 2)),
    ("analisador_foco", "analisar_foco", ("oração", 3)),
    ("perguntas_estudo", "gerar_perguntas", ("família", 2)),
    ("esboco_fala", "montar_esboco", ("convênios", 2)),
    ("comparador_temas", "comparar", ("fé", "oração", 1)),
    ("checklist_acao", "gerar_checklist", ("paz", 2)),
]

for mod_nome, func_nome, args in modulos_teste:
    try:
        mod = __import__(mod_nome)
        fn = getattr(mod, func_nome)
        saida = fn(*args)
        texto = str(saida or "").strip()
        check(len(texto) > 20, f"Módulo {mod_nome}.{func_nome}()", f"{len(texto)} chars gerados")
    except Exception as e:
        check(False, f"Módulo {mod_nome}.{func_nome}()", str(e))

print(f"\nResultado final: {ok} OK | {falhas} FALHA(S)")
sys.exit(1 if falhas else 0)
