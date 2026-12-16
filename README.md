# ARA 846 · Legendas Criativas

![Demo: os balões aparecendo quadro a quadro](assets/demo.gif)

<img src="assets/logo.svg" width="120" align="right" alt="Logo do ARA 846: balão de fala com linhas de legenda">

**Legendas como arte: cada falante com seu balão, cada fala no tempo certo de leitura.**

Parte da família **ARA 8xx — Criação & Mídia**. Ferramenta local e privada:
roda só na sua máquina, sem mandar seu SRT para nuvem nenhuma.

## O que faz

- **Lê SRT de verdade** — com falante marcado no texto (`MARA: ...` ou
  `[Mara] ...`), timecodes `HH:MM:SS,mmm` e validação de blocos invertidos,
  vazios ou sem tempo.
- **Estilo por falante** — na ordem em que cada um aparece, ganha cor, fundo,
  forma de balão (oval, retangular, pensamento, sussurro tracejado, grito
  serrilhado), fonte e posição. Narrador vira **caixa de narração amarela no
  topo**, como nos quadrinhos; fala sem nome também.
- **Timing e legibilidade (CPS)** — caracteres por segundo de cada fala:
  **confortável até 17 CPS**, **atenção até 21**, **rápido demais** acima
  disso. Inclui duração ideal, folga até a próxima fala, detecção de
  sobreposição, fala curta demais (< 0,8 s), longa demais (> 7 s) e quebra
  de linhas refeita em até 42 caracteres.
- **Prévia em quadrinhos (SVG)** — uma página com um quadro por fala, balão
  no estilo do falante, rabicho, personagem e carimbo de CPS.
- **Conversão** — SRT → **WebVTT** com classe de voz (`<v Mara>...`),
  SRT → **ASS** com um estilo nomeado por falante, e SRT → SRT com a quebra
  de linhas refeita.
- **Página de quadrinhos interativa** — cole seu SRT e veja a página
  desenhada, o elenco com os estilos e o placar de legibilidade.

## Demo conferida

`./bin/ara846 demo` (cena fictícia fixa, offline e determinística):

```text
ARA 846 · Legendas Criativas — demo: A cidade sem legendas (demo fictícia, 2026-12-16)
6 falas · 3 falantes (Mara, Narradora, Otto) · 18.5s de cena
CPS médio 16.6 · máximo 28.0 · confortáveis 5 · atenção 0 · rápidas demais 1
  estilo Narradora: balão narracao, #141414 sobre #ffe45e, Verdana, cima
  estilo Mara: balão retangular, #8c1d18 sobre #ffe9c9, Georgia, baixo
  estilo Otto: balão pensamento, #0b5563 sobre #d9f2f0, Courier New, cima
  #1 Narradora 00:00:01,000–00:00:04,200 (3.2s, 45 caracteres, 14.1 CPS, confortável)
  #2 Mara 00:00:04,600–00:00:07,400 (2.8s, 46 caracteres, 16.4 CPS, confortável)
  #3 Otto 00:00:07,800–00:00:09,300 (1.5s, 18 caracteres, 12.0 CPS, confortável)
  #4 Mara 00:00:09,700–00:00:11,700 (2.0s, 56 caracteres, 28.0 CPS, rápido demais)
      ! 28.0 CPS: estenda para 3.3s ou encurte a fala
  #5 Otto 00:00:12,100–00:00:15,500 (3.4s, 50 caracteres, 14.7 CPS, confortável)
  #6 Narradora 00:00:15,900–00:00:19,500 (3.6s, 52 caracteres, 14.4 CPS, confortável)
```

A fala #4 é rápida demais de propósito: é ela que o aviso pega.

![Print da página de quadrinhos](assets/print.png)

![Gráfico de CPS por fala da demo](assets/grafico.svg)

## Como rodar

Só Python 3.10+ e biblioteca padrão — zero dependências.

```bash
./bin/ara846 demo                              # demonstração offline
./bin/ara846 analisar exemplo/legendas.srt     # timing, CPS e estilos
./bin/ara846 analisar exemplo/legendas.srt --json
./bin/ara846 previa exemplo/legendas.srt previa.svg
./bin/ara846 converter exemplo/legendas.srt legendas.vtt
./bin/ara846 converter exemplo/legendas.srt legendas.ass
./bin/ara846 grafico assets/grafico.svg        # SVG determinístico
./bin/ara846 serve                             # http://127.0.0.1:8460
./bin/ara846 --version
```

Ou via `make`: `make demo`, `make test`, `make grafico`, `make serve`,
`make check` (testes + demo + exemplo + diff do gráfico).

### Marcando o falante no SRT

```srt
1
00:00:00,500 --> 00:00:03,800
NARRADORA: O farol apagou às seis, como sempre.

2
00:00:04,200 --> 00:00:06,900
LIA: Você trouxe a chave da casa de máquinas?
```

Sem marca, a fala entra como “Sem nome” e ganha caixa de narração.

## API local

Servidor só em `127.0.0.1:8460`, sem rede externa, sem CDN, sem telemetria.

| Rota | O que devolve |
|---|---|
| `GET /` | página de quadrinhos interativa |
| `GET /api/health` | `{"ok": true, "agente": "ara846", "porta": 8460}` |
| `GET /api/demo` | cena da demo: SRT, estilos, análise e prévia SVG |
| `POST /api/analisar` | corpo `{"srt": "..."}` → estilos, análise, prévia SVG e WebVTT |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem timecode, parser de SRT (falantes, erros, ida e volta), CPS e
vereditos, sobreposição, quebra de linhas, estilos, conversão VTT/ASS,
prévia e gráfico determinísticos (byte a byte contra `assets/grafico.svg`),
CLI e o servidor (health, demo, POST, página, 400/404).

## Privacidade

Tudo local: o servidor escuta apenas em `127.0.0.1`, nada é enviado para
fora, não há contas, rastreadores nem dependências de rede. Seu SRT é seu.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
