"""Página-objeto: uma página de quadrinhos com balões de fala."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 846 · Legendas Criativas</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Verdana, Geneva, sans-serif; color:#141414;
    background:#e8dcc0;
    background-image: radial-gradient(#c9b98d 1.3px, transparent 1.4px);
    background-size: 14px 14px; }
  .pagina { max-width:1060px; margin:22px auto 40px; background:#f7efdc;
    border:5px solid #141414; box-shadow:12px 12px 0 #141414; padding:0 26px 28px; }
  header { text-align:center; border-bottom:5px solid #141414; padding:18px 0 12px;
    position:relative; }
  .selo { position:absolute; top:14px; right:2px; width:86px; height:86px;
    background:#ffe45e; border:3px solid #141414; border-radius:50%;
    display:flex; align-items:center; justify-content:center; text-align:center;
    font-size:11px; font-weight:bold; transform:rotate(12deg); line-height:1.25; }
  .edicao { position:absolute; top:18px; left:2px; font-size:11px; font-weight:bold;
    letter-spacing:2px; border:2.5px solid #141414; padding:4px 8px; background:#fff;
    transform:rotate(-3deg); }
  h1 { font-family: Georgia, 'Times New Roman', serif; font-size:52px; margin:8px 0 2px;
    letter-spacing:1px; text-transform:uppercase; }
  h1 .vermelho { color:#c0392b; }
  .sub { font-size:13px; letter-spacing:3px; text-transform:uppercase; margin:0; }
  .caixa-narracao { background:#ffe45e; border:3px solid #141414; padding:10px 14px;
    font-family:Georgia, serif; font-style:italic; margin:18px 0 4px;
    box-shadow:5px 5px 0 #141414; }
  h2 { font-family:Georgia, serif; text-transform:uppercase; letter-spacing:1px;
    font-size:20px; margin:26px 0 10px; }
  h2 span { background:#141414; color:#ffe45e; padding:2px 10px; }
  .quadros { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
  @media (max-width:720px){ .quadros{grid-template-columns:1fr;} h1{font-size:34px;} }
  .quadro { border:4px solid #141414; min-height:190px; position:relative;
    padding:16px 16px 44px; overflow:hidden; }
  .quadro:nth-child(6n+1){background:#cfe8f5} .quadro:nth-child(6n+2){background:#fde8d7}
  .quadro:nth-child(6n+3){background:#e4f0d8} .quadro:nth-child(6n+4){background:#f9e2ec}
  .quadro:nth-child(6n+5){background:#e8e4f7} .quadro:nth-child(6n+6){background:#fff3bf}
  .balao { position:relative; margin:0 auto; max-width:88%; text-align:center;
    padding:16px 20px; border:3px solid #141414; font-size:16px; line-height:1.45;
    background:#fff; }
  .balao::after { content:""; position:absolute; left:50%; bottom:-17px;
    border:9px solid transparent; border-top:16px solid #141414; transform:translateX(-50%); }
  .forma-oval { border-radius:50% / 42%; }
  .forma-retangular { border-radius:6px; }
  .forma-narracao { border-radius:4px; font-family:Georgia,serif; font-style:italic;
    text-align:left; }
  .forma-narracao::after { display:none; }
  .forma-sussurro { border-style:dashed; border-radius:50% / 42%; font-style:italic; }
  .forma-pensamento { border-radius:44px; font-style:italic;
    box-shadow: -34px 26px 0 -18px #fff, -52px 52px 0 -24px #fff; }
  .forma-grito { font-weight:bold; text-transform:uppercase;
    clip-path: polygon(50% 0,58% 12%,72% 3%,76% 16%,90% 12%,88% 27%,100% 32%,92% 44%,
      100% 56%,90% 63%,96% 78%,82% 79%,84% 94%,70% 87%,62% 100%,52% 89%,40% 100%,
      34% 87%,20% 95%,18% 80%,4% 82%,10% 67%,0 56%,10% 46%,2% 33%,15% 28%,12% 13%,
      26% 17%,30% 3%,42% 12%); border:none; padding:30px 34px; }
  .personagem { position:absolute; bottom:34px; left:26px; width:52px; height:52px;
    border:3px solid #141414; border-radius:50%; background:#fff; }
  .personagem::before,.personagem::after { content:""; position:absolute; top:18px;
    width:6px; height:6px; border-radius:50%; background:#141414; }
  .personagem::before{left:13px} .personagem::after{right:13px}
  .personagem i { position:absolute; left:50%; bottom:11px; width:18px; height:9px;
    border-bottom:3px solid #141414; border-radius:50%; transform:translateX(-50%); }
  .legenda-quadro { position:absolute; left:0; right:0; bottom:0; background:#141414;
    color:#ffe45e; font-size:11.5px; padding:6px 10px; letter-spacing:.4px; }
  .legenda-quadro b { color:#fff; }
  .carimbo { position:absolute; top:10px; right:10px; font-size:10px; font-weight:bold;
    letter-spacing:1px; padding:3px 7px; border:2.5px solid; transform:rotate(6deg);
    background:#fff; text-transform:uppercase; }
  .ok{color:#1e7d46;border-color:#1e7d46} .meio{color:#b06f00;border-color:#b06f00}
  .ruim{color:#c0392b;border-color:#c0392b}
  .elenco { display:flex; flex-wrap:wrap; gap:10px; }
  .ficha { border:3px solid #141414; padding:8px 12px; background:#fff;
    box-shadow:4px 4px 0 #141414; font-size:13px; }
  .ficha .amostra { display:inline-block; width:16px; height:16px; border:2.5px solid;
    border-radius:50%; vertical-align:-3px; margin-right:7px; }
  .roteiro { display:grid; grid-template-columns:1.25fr .75fr; gap:18px; align-items:start; }
  @media (max-width:720px){ .roteiro{grid-template-columns:1fr;} }
  textarea { width:100%; min-height:300px; border:3.5px solid #141414; padding:14px;
    font-family:'Courier New', monospace; font-size:13.5px; line-height:1.55;
    background:repeating-linear-gradient(#fffdf4,#fffdf4 27px,#e5d9b8 28px);
    box-shadow:6px 6px 0 #141414; resize:vertical; }
  button { font:inherit; font-weight:bold; cursor:pointer; border:3.5px solid #141414;
    background:#c0392b; color:#fff; padding:12px 20px; font-size:15px;
    box-shadow:5px 5px 0 #141414; text-transform:uppercase; letter-spacing:1px; }
  button:active { transform:translate(3px,3px); box-shadow:2px 2px 0 #141414; }
  button.secundario { background:#ffe45e; color:#141414; }
  .botoes { display:flex; gap:12px; flex-wrap:wrap; margin-top:14px; }
  .placar { border:3.5px solid #141414; background:#fff; box-shadow:6px 6px 0 #141414;
    padding:14px 16px; font-size:14px; line-height:1.7; }
  .placar .numero { font-family:Georgia,serif; font-size:34px; font-weight:bold; }
  .avisos { margin:8px 0 0; padding-left:18px; font-size:13px; line-height:1.6; }
  .erro { background:#fde3e0; border:3px solid #c0392b; padding:10px 14px; display:none;
    margin-top:14px; font-size:14px; }
  footer { border-top:4px solid #141414; margin-top:30px; padding-top:12px;
    font-size:12px; text-align:center; letter-spacing:1px; }
  .onomatopeia { font-family:Georgia,serif; font-weight:bold; color:#c0392b;
    transform:rotate(-4deg); display:inline-block; }
</style>
</head>
<body>
<div class="pagina">
  <header>
    <div class="edicao">Nº 846 · 8XX</div>
    <div class="selo">100%<br>LOCAL!<br>SEM NUVEM</div>
    <h1>Legendas <span class="vermelho">Criativas</span></h1>
    <p class="sub">legendas como arte · balão por falante · leitura no tempo certo</p>
  </header>

  <p class="caixa-narracao">Nesta edição: cada falante ganha cor, forma de balão e fonte
  próprios — e cada fala é medida em caracteres por segundo (CPS), para ninguém
  precisar pausar o vídeo para conseguir ler. <span class="onomatopeia">PÁGINA VIRADA!</span></p>

  <h2><span>A página</span></h2>
  <div class="quadros" id="quadros"></div>

  <h2><span>Elenco &amp; estilos</span></h2>
  <div class="elenco" id="elenco"></div>

  <h2><span>Roteiro (seu SRT)</span></h2>
  <div class="roteiro">
    <div>
      <textarea id="srt" spellcheck="false" aria-label="Texto SRT"></textarea>
      <div class="botoes">
        <button id="analisar">Desenhar a página</button>
        <button id="demo" class="secundario">Voltar à demo</button>
      </div>
      <div class="erro" id="erro"></div>
    </div>
    <div class="placar" id="placar">Carregando a edição…</div>
  </div>

  <footer>ARA 846 · roda só em 127.0.0.1:8460 · seu SRT não sai desta máquina ·
  confortável até 17 CPS · limite 21 CPS</footer>
</div>
<script>
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g,
  c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let srtDemo = "";

function desenhar(dados) {
  const estilos = dados.estilos, analise = dados.analise;
  $("quadros").innerHTML = analise.falas.map(f => {
    const e = estilos[f.falante] || {};
    const classe = f.veredito === "confortável" ? "ok"
      : f.veredito === "atenção" ? "meio" : "ruim";
    return `<section class="quadro">
      <div class="carimbo ${classe}">${esc(f.veredito)}</div>
      <div class="balao forma-${esc(e.forma || "oval")}"
           style="background:${esc(e.fundo)};color:${esc(e.cor)};
                  border-color:${esc(e.cor)};font-family:${esc(e.fonte)};
                  ${e.negrito ? "font-weight:bold;" : ""}
                  ${e.italico ? "font-style:italic;" : ""}">${esc(f.texto)}</div>
      <div class="personagem"><i></i></div>
      <div class="legenda-quadro"><b>${esc(f.falante.toUpperCase())}</b>
        · ${f.inicio.toFixed(1)}s–${f.fim.toFixed(1)}s · ${f.caracteres} caracteres
        · <b>${f.cps} CPS</b> · ideal ${f.duracao_ideal}s</div>
    </section>`;
  }).join("");
  $("elenco").innerHTML = Object.entries(estilos).map(([nome, e]) =>
    `<div class="ficha"><span class="amostra"
       style="background:${esc(e.fundo)};border-color:${esc(e.cor)}"></span>
     <b>${esc(nome)}</b> · balão ${esc(e.forma)} · ${esc(e.posicao)} ·
     ${esc(e.fonte.split(",")[0])}</div>`).join("");
  const r = analise.resumo;
  const avisos = analise.falas.flatMap(f =>
    f.avisos.map(a => `<li><b>#${f.indice} ${esc(f.falante)}:</b> ${esc(a)}</li>`));
  $("placar").innerHTML =
    `<span class="numero">${r.cps_medio}</span> CPS médio<br>` +
    `${r.total_falas} falas · ${r.falantes.length} falantes · ` +
    `${r.duracao_total}s de cena<br>` +
    `confortáveis: <b>${r.confortaveis}</b> · atenção: <b>${r.atencao}</b> · ` +
    `rápidas demais: <b>${r.rapidas_demais}</b>` +
    (avisos.length ? `<ul class="avisos">${avisos.join("")}</ul>`
                   : `<p>Nenhum aviso. Página aprovada pelo editor.</p>`);
}

async function carregarDemo() {
  const r = await fetch("/api/demo");
  const d = await r.json();
  srtDemo = d.srt;
  $("srt").value = d.srt;
  desenhar(d);
  $("erro").style.display = "none";
}

$("analisar").onclick = async () => {
  const r = await fetch("/api/analisar", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({srt: $("srt").value})});
  const d = await r.json();
  if (!r.ok) {
    $("erro").textContent = "O editor recusou: " + (d.erro || r.status);
    $("erro").style.display = "block";
    return;
  }
  $("erro").style.display = "none";
  desenhar(d);
};
$("demo").onclick = () => { $("srt").value = srtDemo; carregarDemo(); };
carregarDemo();
</script>
</body>
</html>
"""
