let BASE_ITENS = [];
let ULTIMO_TEXTO = "";
let ULTIMO_TEMA = "";

function normalizar(str) {
  return (str || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
}

async function carregarBase() {
  const badge = document.getElementById("badgeBase");
  if (badge) badge.textContent = "Carregando...";
  BASE_ITENS = [];
  const caminhos = ["./base_cerebro.json", "../base_cerebro.json"];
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
  if (badge) {
    badge.textContent = BASE_ITENS.length ? `Acervo: ${BASE_ITENS.length} itens` : "Modo site portátil";
  }
}

function selecionarItens(consulta, limite = 3) {
  const qNorm = normalizar(consulta);
  const palavras = qNorm.split(/\s+/).filter((p) => p.length >= 2);
  if (!BASE_ITENS.length) return [];
  const pontuados = BASE_ITENS.map((it) => {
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
  ULTIMO_TEMA = txt;
  const itens = selecionarItens(txt, 3);
  ULTIMO_TEXTO = itens.length
    ? `MAIA — ${txt}\n\n` +
      itens
        .map(
          (it, i) =>
            `${i + 1}) [${it.area || "Estudo"}] ${it.tema || ""} (${it.referencia || ""})\n   ${it.valor_principio || ""}\n   Últimos dias: ${it.ultimos_dias || ""}`
        )
        .join("\n\n")
    : `Tema "${txt}": interface do site pronta. Coloque base_cerebro.json junto ao site para puxar os itens do acervo.`;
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
  const itens = selecionarItens(termo, 6);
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
cd ~/projetos/maia-cerebro-hibrido && \
cat << 'EOF' > app_web/app.js
let BASE_ITENS = [];
let ULTIMO_TEXTO = "";
let ULTIMO_TEMA = "";

function normalizar(str) {
  return (str || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
}

async function carregarBase() {
  const badge = document.getElementById("badgeBase");
  if (badge) badge.textContent = "Carregando...";
  BASE_ITENS = [];
  const caminhos = ["./base_cerebro.json", "../base_cerebro.json"];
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
  if (badge) {
    badge.textContent = BASE_ITENS.length ? `Acervo: ${BASE_ITENS.length} itens` : "Modo site portátil";
  }
}

function selecionarItens(consulta, limite = 3) {
  const qNorm = normalizar(consulta);
  const palavras = qNorm.split(/\s+/).filter((p) => p.length >= 2);
  if (!BASE_ITENS.length) return [];
  const pontuados = BASE_ITENS.map((it) => {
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
  ULTIMO_TEMA = txt;
  const itens = selecionarItens(txt, 3);
  ULTIMO_TEXTO = itens.length
    ? `MAIA — ${txt}\n\n` +
      itens
        .map(
          (it, i) =>
            `${i + 1}) [${it.area || "Estudo"}] ${it.tema || ""} (${it.referencia || ""})\n   ${it.valor_principio || ""}\n   Últimos dias: ${it.ultimos_dias || ""}`
        )
        .join("\n\n")
    : `Tema "${txt}": interface do site pronta. Coloque base_cerebro.json junto ao site para puxar os itens do acervo.`;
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
  const itens = selecionarItens(termo, 6);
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

window.addEventListener("DOMContentLoaded", carregarBase);
