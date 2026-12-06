let BASE_ITENS = [];
let ULTIMO_TEXTO = "";
let FAVORITOS = [];

const SINONIMOS_WEB = {
  fe: ["confianca", "testemunho", "firmeza", "crenca"],
  paz: ["calma", "serenidade", "consolo", "tranquilidade"],
  oracao: ["orar", "suplica", "falar com deus"],
  convenio: ["promessa", "alianca", "templo"],
  ronda: ["vigilancia", "atencao", "cuidado"],
  hino: ["musica", "louvor", "cantico"],
  familia: ["lar", "casa", "unidade"],
};

function normalizar(str) {
  return (str || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
}

function expandirConsulta(consulta) {
  const tokens = normalizar(consulta).split(/\s+/).filter((p) => p.length >= 2);
  const exp = new Set(tokens);
  tokens.forEach((t) => {
    Object.keys(SINONIMOS_WEB).forEach((k) => {
      const lista = SINONIMOS_WEB[k];
      if (t === k || lista.includes(t)) {
        exp.add(k);
        lista.forEach((x) => exp.add(x));
      }
    });
  });
  return { diretos: tokens, expandidos: Array.from(exp) };
}

function carregarFavoritosLocal() {
  try {
    const salvo = localStorage.getItem("maia_favoritos_v1");
    FAVORITOS = salvo ? JSON.parse(salvo) : [];
    if (!Array.isArray(FAVORITOS)) FAVORITOS = [];
  } catch (e) {
    FAVORITOS = [];
  }
  renderizarFavoritos();
}

function salvarFavoritosLocal() {
  try {
    localStorage.setItem("maia_favoritos_v1", JSON.stringify(FAVORITOS));
  } catch (e) {}
}

function salvarFavoritoAtual(idOrigem) {
  const el = document.getElementById(idOrigem);
  const texto = (el ? el.textContent : "").trim();
  if (!texto) return;
  FAVORITOS.unshift({
    data: new Date().toLocaleString("pt-BR"),
    texto: texto,
  });
  FAVORITOS = FAVORITOS.slice(0, 35);
  salvarFavoritosLocal();
  renderizarFavoritos();
}

function limparFavoritos() {
  FAVORITOS = [];
  salvarFavoritosLocal();
  renderizarFavoritos();
}

function renderizarFavoritos() {
  const out = document.getElementById("saidaFavoritos");
  if (!out) return;
  if (!FAVORITOS.length) {
    out.textContent = "Nenhum item salvo nos favoritos ainda.";
    return;
  }
  out.textContent = FAVORITOS.map(
    (f, i) => `${i + 1}. [${f.data}]\n${f.texto}`
  ).join("\n\n----------------------------------------\n\n");
}

function baixarTexto(idOrigem, nomeArquivo) {
  const el = document.getElementById(idOrigem);
  const conteudo = (el ? el.textContent : "") || "";
  try {
    const blob = new Blob([conteudo], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = nomeArquivo || "maia_estudo.txt";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  } catch (e) {}
}

async function carregarBase() {
  const badge = document.getElementById("badgeBase");
  if (badge) badge.textContent = "Carregando...";
  BASE_ITENS = [];
  const caminhos = [
    "./base_cerebro.json",
    "../base_cerebro.json",
    "../cerebro_ia/dados/base_cerebro.json",
  ];
  for (const caminho of caminhos) {
    try {
      const resp = await fetch(caminho);
      if (resp.ok) {
        const dados = await resp.json();
        if (Array.isArray(dados) && dados.length) {
          BASE_ITENS = dados;
          break;
        }
      }
    } catch (e) {}
  }
  if (!BASE_ITENS.length && Array.isArray(window.MAIA_BASE_EMBUTIDA) && window.MAIA_BASE_EMBUTIDA.length) {
    BASE_ITENS = window.MAIA_BASE_EMBUTIDA;
  }
  if (badge) {
    badge.textContent = BASE_ITENS.length
      ? `Acervo: ${BASE_ITENS.length} itens`
      : "Modo site inteligente";
  }
}

function selecionarItens(consulta, limite = 3, excluirRonda = false) {
  const qNorm = normalizar(consulta);
  const { diretos, expandidos } = expandirConsulta(consulta);
  const pool = excluirRonda
    ? BASE_ITENS.filter((it) => !normalizar(`${it.area || ""} ${it.tema || ""} ${it.id || ""}`).includes("ronda"))
    : BASE_ITENS;
  if (!pool.length) return [];

  const pontuados = pool.map((it) => {
    const titulo = normalizar(`${it.tema || ""} ${it.area || ""}`);
    const corpo = normalizar(
      `${it.referencia || ""} ${it.resumo_escritura || ""} ${it.valor_principio || ""} ${it.ultimos_dias || ""}`
    );
    let score = 0;
    expandidos.forEach((p) => {
      const pesoBase = diretos.includes(p) ? 3 : 1;
      if (titulo.includes(p)) score += 3 * pesoBase;
      if (corpo.includes(p)) score += 1.5 * pesoBase;
    });
    if (qNorm && (titulo.includes(qNorm) || corpo.includes(qNorm))) score += 5;
    return { score, it };
  });

  pontuados.sort((a, b) => b.score - a.score);
  const fortes = pontuados.filter((x) => x.score > 0).slice(0, limite).map((x) => x.it);
  return fortes.length ? fortes : pontuados.slice(0, limite).map((x) => x.it);
}

function montarRespostaInteligente(txt, itens) {
  if (!itens.length) {
    return `MAIA — ${txt}\n\nBase ainda sem correspondência direta. Tente outro termo ou carregue a base completa.`;
  }
  const principios = itens
    .map((it, i) => `${i + 1}) [${it.area || "Estudo"}] ${it.tema || ""} (${it.referencia || ""})\n   • Princípio: ${it.valor_principio || it.resumo_escritura || ""}\n   • Últimos dias: ${it.ultimos_dias || ""}`)
    .join("\n\n");
  return `MAIA — Síntese sobre: ${txt}\n\n${principios}`;
}

function executarConversa() {
  const txt = (document.getElementById("entradaConversa").value || "").trim();
  const out = document.getElementById("saidaConversa");
  if (!txt) {
    out.textContent = ULTIMO_TEXTO || "Digite um tema ou pedido para começar.";
    return;
  }
  const norm = normalizar(txt);
  if (norm === "diminui" || norm.startsWith("diminui ")) {
    aplicarDiminuir();
    return;
  }
  if (norm === "aumenta" || norm.startsWith("aumenta ")) {
    aplicarAumentar();
    return;
  }
  const itens = selecionarItens(txt, 3, false);
  ULTIMO_TEXTO = montarRespostaInteligente(txt, itens);
  out.textContent = ULTIMO_TEXTO;
}

function aplicarAumentar() {
  const out = document.getElementById("saidaConversa");
  if (!ULTIMO_TEXTO) {
    out.textContent = "Gere uma resposta primeiro para poder aumentar.";
    return;
  }
  ULTIMO_TEXTO =
    ULTIMO_TEXTO +
    "\n\nAmpliação prática:\n• Escolher um princípio central para aplicar hoje com constância.\n• Fortalecer a paz no lar e a fidelidade aos convênios.\n• Manter vigilância serena diante dos sinais e desafios dos últimos dias.";
  out.textContent = ULTIMO_TEXTO;
}

function aplicarDiminuir() {
  const out = document.getElementById("saidaConversa");
  if (!ULTIMO_TEXTO) {
    out.textContent = "Gere uma resposta primeiro para poder diminuir.";
    return;
  }
  const linhas = ULTIMO_TEXTO.split("\n").map((l) => l.trim()).filter(Boolean);
  ULTIMO_TEXTO = "Resumo essencial:\n\n" + linhas.slice(0, 6).join("\n");
  out.textContent = ULTIMO_TEXTO;
}

function executarPesquisa() {
  const termo = document.getElementById("entradaPesquisa").value;
  const out = document.getElementById("saidaPesquisa");
  const itens = selecionarItens(termo, 6, false);
  out.textContent = itens.length
    ? itens
        .map(
          (it, i) =>
            `${i + 1}. ${it.tema || ""} [${it.area || ""}] — ${it.referencia || ""}\n   ${it.valor_principio || ""}`
        )
        .join("\n\n")
    : "Nenhum item encontrado.";
}

function executarRonda() {
  const foco = normalizar(document.getElementById("entradaRonda").value);
  const out = document.getElementById("saidaRonda");
  let itens = BASE_ITENS.filter((it) =>
    normalizar(`${it.area || ""} ${it.tema || ""} ${it.id || ""}`).includes("ronda")
  );
  if (foco) {
    const f = itens.filter((it) =>
      normalizar(`${it.tema || ""} ${it.valor_principio || ""} ${it.ultimos_dias || ""}`).includes(foco)
    );
    if (f.length) itens = f;
  }
  out.textContent = itens.length
    ? itens
        .map(
          (it, i) =>
            `RONDA ${i + 1}: ${it.tema || ""} (${it.referencia || ""})\n• ${it.valor_principio || ""}\n• Últimos dias: ${it.ultimos_dias || ""}`
        )
        .join("\n\n")
    : "Bloco da Ronda pronto para exibir quando houver itens de Ronda na base.";
}

function executarMusicas() {
  const filtro = normalizar(document.getElementById("entradaMusicas").value);
  const out = document.getElementById("saidaMusicas");
  let itens = BASE_ITENS.filter((it) => {
    const blob = normalizar(`${it.area || ""} ${it.tema || ""} ${it.id || ""}`);
    return blob.includes("musica") || blob.includes("hino") || blob.includes("jovens") || blob.includes("crianca");
  });
  if (filtro) {
    const f = itens.filter((it) =>
      normalizar(`${it.tema || ""} ${it.referencia || ""} ${it.valor_principio || ""}`).includes(filtro)
    );
    if (f.length) itens = f;
  }
  out.textContent = itens.length
    ? itens
        .map(
          (it, i) =>
            `MÚSICA / HINO ${i + 1}: ${it.tema || ""} (${it.referencia || ""})\n• ${it.valor_principio || ""}`
        )
        .join("\n\n")
    : "Nenhum hino ou música encontrado na base carregada no momento.";
}

function executarPlanoEstudo() {
  const tema = (document.getElementById("entradaPlano").value || "Fé e Paz").trim();
  const dias = Math.max(1, Math.min(parseInt(document.getElementById("diasPlano").value || "5", 10) || 5, 10));
  const out = document.getElementById("saidaPlano");
  const itens = selecionarItens(tema, dias, true);

  let texto = `PLANO DE ESTUDO (${dias} DIAS) — ${tema.toUpperCase()}\n` + "========================================\n\n";
  for (let d = 1; d <= dias; d++) {
    const it = itens[(d - 1) % Math.max(itens.length, 1)] || {};
    texto +=
      `Dia ${d}: ${it.tema || tema} [${it.area || "Estudo"}]\n` +
      `  • Princípio: ${it.valor_principio || "Refletir com calma sobre o tema."}\n` +
      `  • Últimos dias: ${it.ultimos_dias || "Cultivar paz, fé e preparo."}\n` +
      `  • Passo prático: aplicar uma pequena ação hoje.\n\n`;
  }
  out.textContent = texto.trim();
}

function executarRoteiro() {
  const tema = (document.getElementById("entradaRoteiro").value || "Estudo e Aplicação").trim();
  const out = document.getElementById("saidaRoteiro");
  const itens = selecionarItens(tema, 2, true);
  const refTexto = itens.length
    ? itens.map((it) => `- ${it.tema || ""} (${it.referencia || ""}): ${it.valor_principio || ""}`).join("\n")
    : `- Ponto central sobre ${tema} com foco em aplicação prática.`;

  out.textContent =
    `ROTEIRO ESTRUTURADO — ${tema}\n` +
    "====================================\n" +
    `1. Abertura e foco: apresentar o tema "${tema}" com clareza.\n` +
    `2. Bases e princípios:\n${refTexto}\n` +
    "3. Aplicação no dia a dia: escolher uma atitude concreta para esta semana.\n" +
    "4. Fechamento: recapitular o ponto principal e encerrar com serenidade.";
}

function executarRefinador() {
  const bruto = (document.getElementById("entradaRefinador").value || "").trim();
  const tom = (document.getElementById("tomRefinador").value || "sereno").trim();
  const out = document.getElementById("saidaRefinador");
  if (!bruto) {
    out.textContent = "Digite um rascunho de mensagem para corrigir e refinar.";
    return;
  }
  let polido = bruto.replace(/\s+/g, " ");
  if (!/[.!?]$/.test(polido)) polido += ".";
  polido = polido.charAt(0).toUpperCase() + polido.slice(1);
  if (tom === "acolhedor") {
    polido = `Olá! Passando com carinho para compartilhar: ${polido} Seguimos à disposição.`;
  } else if (tom === "sereno") {
    polido = `${polido} Que possamos seguir com paz, clareza e atenção no dia a dia.`;
  }
  out.textContent = `MENSAGEM REFINADA (${tom.toUpperCase()}):\n\n${polido}`;
}


function limparConversa() {
  ULTIMO_TEXTO = "";
  const ent = document.getElementById("entradaConversa");
  const out = document.getElementById("saidaConversa");
  if (ent) ent.value = "";
  if (out) out.textContent = "Pronto para conversar.";
}


function baixarFavoritosJson() {
  const conteudo = JSON.stringify(FAVORITOS, null, 2);
  try {
    const blob = new Blob([conteudo], { type: "application/json;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "maia_favoritos.json";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  } catch (e) {}
}


function importarFavoritosJson(event) {
  const arq = event && event.target && event.target.files && event.target.files[0];
  if (!arq) return;
  const leitor = new FileReader();
  leitor.onload = function(e) {
    try {
      const dados = JSON.parse(e.target.result || "[]");
      if (Array.isArray(dados)) {
        FAVORITOS = dados.concat(FAVORITOS).slice(0, 40);
        salvarFavoritosLocal();
        renderizarFavoritos();
      }
    } catch (err) {}
  };
  leitor.readAsText(arq, "utf-8");
}

function trocarAba(idAba, btn) {
  document.querySelectorAll(".painel").forEach((p) => p.classList.remove("ativo"));
  document.querySelectorAll(".aba-btn").forEach((b) => b.classList.remove("ativa"));
  document.getElementById(idAba).classList.add("ativo");
  if (btn) btn.classList.add("ativa");
}

function copiarSaida(id) {
  const el = document.getElementById(id);
  if (el && navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(el.textContent || "").catch(() => {});
  }
}

window.addEventListener("DOMContentLoaded", () => {
  carregarBase();
  carregarFavoritosLocal();
});
