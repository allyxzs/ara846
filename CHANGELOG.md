# Changelog

## 1.0.0 — 2026-12-16

- Primeira versão do ARA 846 Legendas Criativas (família 8xx Criação & Mídia).
- Leitura de SRT com falante marcado (`MARA: ...` ou `[Mara] ...`),
  estilo por falante (cor, forma de balão, fonte e posição; narrador
  vira caixa de narração no topo, como nos quadrinhos).
- Timing e legibilidade por fala: duração, caracteres, CPS
  (confortável até 17, limite 21), duração ideal, folga/sobreposição
  e avisos acionáveis.
- Prévia SVG em página de quadrinhos, gráfico de CPS da demo e
  conversão para WebVTT (classe de voz), ASS (estilo por falante)
  e SRT com quebra de linhas refeita.
- Página de quadrinhos interativa em 127.0.0.1:8460: cole um SRT e
  veja os quadros, os balões e o placar de legibilidade.
