let BASE_ITENS = [];
let ULTIMO_TEXTO = "";
let FAVORITOS = [];

function normalizar(str) {
  return (str || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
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
  FAVORITOS = FAVORITOS.slice(0, 30);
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
      : "Modo site avançado";
  }
}

function selecionarItens(consulta, limite = 3, excluirRonda = false) {
  const qNorm = normalizar(consulta);
  const palavras = qNorm.split(/\s+/).filter((p) => p.length >= 2);
  const pool = excluirRonda
    ? BASE_ITENS.filter((it) => !normalizar(`${it.area || ""} ${it.tema || ""} ${it.id || ""}`).includes("ronda"))
    : BASE_ITENS;
  if (!pool.length) return [];
  const pontuados = pool.map((it) => {
    const blob = normalizar(
      `${it.area || ""} ${it.tema || ""} ${it.referencia || ""} ${it.resumo_escritura || ""} ${it.valor_principio || ""} ${it.ultimos_dias || ""}`
    );
    let score = 0;
    palavras.forEach((p) => { if (blob.includes(p)) score += 2; });
    if (qNorm && blob.includes(qNorm)) score += 4;
    return { score, it };
  });
  pontuados.sort((a, b) => b.score - a.score);
  const fortes = pontuados.filter((x) => x.score > 0).slice(0, limite).map((x) => x.it);
  return fortes.length ? fortes : pontuados.slice(0, limite).map((x) => x.it);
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
  ULTIMO_TEXTO = itens.length
    ? `MAIA — ${txt}\n\n` +
      itens
        .map(
          (it, i) =>
            `${i + 1}) [${it.area || "Estudo"}] ${it.tema || ""} (${it.referencia || ""})\n   ${it.valor_principio || ""}\n   Últimos dias: ${it.ultimos_dias || ""}`
        )
        .join("\n\n")
    : `Tema "${txt}": site avançado ativo. Coloque base_cerebro.json junto ao site para puxar os itens do acervo.`;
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
    "\n\nAmpliação: aplicar o princípio com constância no dia a dia, cultivar paz no lar e manter vigilância serena nos últimos dias.";
  out.textContent = ULTIMO_TEXTO;
}

function aplicarDiminuir() {
  const out = document.getElementById("saidaConversa");
  if (!ULTIMO_TEXTO) {
    out.textContent = "Gere uma resposta primeiro para poder diminuir.";
    return;
  }
  const partes = ULTIMO_TEXTO.split(/(?<=[.!?])\s+/).filter(Boolean);
  ULTIMO_TEXTO = "Resumo:\n\n" + partes.slice(0, 2).join(" ");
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
    : "Nenhum item encontrado ou base_cerebro.json ainda não colocada junto ao site.";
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
    : "Bloco da Ronda pronto para exibir quando base_cerebro.json estiver carregado.";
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
