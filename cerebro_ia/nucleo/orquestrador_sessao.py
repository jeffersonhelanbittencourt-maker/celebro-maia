from corretor_e_refinador import refinar_mensagem
from intencao_maia import classificar_intencao, detectar_comando_tamanho
from motor_avancado_maia import buscar_ranqueado, compor_resposta_avancada
from plano_e_conexoes import gerar_plano_estudo


class SessaoMAIA:
    def __init__(self):
        self.ultimo_texto = ""
        self.ultimo_tema = ""

    def responder(self, entrada):
        texto = (entrada or "").strip()
        if not texto:
            return self.ultimo_texto or "Digite um tema ou comando para começar."

        cmd = detectar_comando_tamanho(texto)
        if cmd == "aumenta" and self.ultimo_texto:
            self.ultimo_texto = (
                self.ultimo_texto
                + "\n\nAmpliação: aplicar o princípio com constância no dia a dia, "
                + "cultivar paz e manter vigilância serena nos últimos dias."
            )
            return self.ultimo_texto

        if cmd == "diminui" and self.ultimo_texto:
            linhas = [ln for ln in self.ultimo_texto.splitlines() if ln.strip()]
            self.ultimo_texto = "Resumo:\n\n" + "\n".join(linhas[:5])
            return self.ultimo_texto

        intencao = classificar_intencao(texto)
        self.ultimo_tema = texto

        if intencao == "ronda":
            itens = [
                it for it in buscar_ranqueado(texto, limite=5, excluir_ronda=False)
                if "ronda" in f"{it.get('area', '')} {it.get('id', '')}".lower()
            ]
            self.ultimo_texto = (
                "RONDA (MÓDULO SEPARADO)\n\n"
                + "\n\n".join(
                    f"• {it.get('tema', '')} ({it.get('referencia', '')}): {it.get('valor_principio', '')}"
                    for it in itens
                )
                if itens
                else "Bloco da Ronda pronto: nenhum item específico encontrado para este filtro."
            )
            return self.ultimo_texto

        if intencao == "plano":
            self.ultimo_texto = gerar_plano_estudo(texto, dias=5, incluir_ronda=False)
            return self.ultimo_texto

        if intencao == "refinar":
            res = refinar_mensagem(texto, tom="sereno")
            self.ultimo_texto = res.get("texto", "")
            return self.ultimo_texto

        comp = compor_resposta_avancada(texto, modo="normal", limite=3)
        self.ultimo_texto = comp.get("texto", "")
        return self.ultimo_texto
