"""Núcleo do ARA 846: SRT, estilo por falante, timing/CPS e prévia SVG.

Tudo local e só com a biblioteca padrão. A ideia: legenda não é só texto
no rodapé — cada falante ganha cor, forma de balão e posição próprias,
e cada fala é conferida quanto à legibilidade (caracteres por segundo).
"""
import html
import re
import textwrap

PORTA = 8460
CPS_CONFORTAVEL = 17.0   # teto confortável de leitura (prática comum)
CPS_LIMITE = 21.0        # acima disso a maioria não acompanha
MAX_LINHA = 42           # caracteres por linha de legenda
MAX_LINHAS = 2
DUR_MINIMA = 0.8         # segundos; abaixo pisca e some
DUR_MAXIMA = 7.0

# Paleta de tinta de quadrinhos: (cor do texto/borda, fundo do balão, forma)
PALETA = [
    ("#141414", "#ffffff", "oval"),
    ("#8c1d18", "#ffe9c9", "retangular"),
    ("#0b5563", "#d9f2f0", "pensamento"),
    ("#5b2a86", "#efe4fb", "sussurro"),
    ("#7a4a00", "#fff3bf", "grito"),
    ("#14532d", "#e2f4e4", "oval"),
    ("#9c2b5e", "#fde3ef", "retangular"),
    ("#1d3f8c", "#e0eaff", "pensamento"),
]
FONTES = ["Verdana, sans-serif", "Georgia, serif", "Courier New, monospace",
          "Trebuchet MS, sans-serif"]
POSICOES = ["baixo", "baixo", "cima", "baixo"]


class ErroLegenda(Exception):
    pass


# ---------------------------------------------------------------- tempo
_TEMPO_RE = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})")


def parse_tempo(texto):
    m = _TEMPO_RE.fullmatch(texto.strip())
    if not m:
        raise ErroLegenda(f"timecode inválido: {texto!r} (use HH:MM:SS,mmm)")
    h, mi, s, ms = m.groups()
    if int(mi) > 59 or int(s) > 59:
        raise ErroLegenda(f"timecode inválido: {texto!r}")
    return int(h) * 3600 + int(mi) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def fmt_tempo(segundos, separador=","):
    if segundos < 0:
        raise ErroLegenda("tempo negativo")
    total_ms = int(round(segundos * 1000))
    h, resto = divmod(total_ms, 3600000)
    mi, resto = divmod(resto, 60000)
    s, ms = divmod(resto, 1000)
    return f"{h:02d}:{mi:02d}:{s:02d}{separador}{ms:03d}"


# ------------------------------------------------------------------ SRT
_FALANTE_RE = re.compile(
    r"^(?:-\s*)?(?:\[([^\]]{1,30})\]\s*|([A-ZÀ-Ú][A-ZÀ-Ú0-9 .'-]{0,29}):\s*)(.*)$")


def _separar_falante(texto):
    """'MARA: oi' ou '[Mara] oi' -> (falante, fala). Sem marca: (None, texto)."""
    primeira, _, resto = texto.partition("\n")
    m = _FALANTE_RE.match(primeira.strip())
    if not m:
        return None, texto
    falante = (m.group(1) or m.group(2)).strip().title()
    fala = m.group(3).strip()
    if resto.strip():
        fala = (fala + "\n" + resto.strip()).strip()
    return falante, fala


def parse_srt(texto):
    """Lê um SRT e devolve lista de falas (dicts), na ordem do arquivo."""
    if not isinstance(texto, str) or not texto.strip():
        raise ErroLegenda("SRT vazio")
    texto = texto.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    falas = []
    for bloco in re.split(r"\n\s*\n", texto.strip()):
        linhas = [ln.rstrip() for ln in bloco.strip().split("\n") if ln.strip()]
        if not linhas:
            continue
        if "-->" not in linhas[0]:
            if linhas[0].strip().isdigit():
                linhas = linhas[1:]
            if not linhas or "-->" not in linhas[0]:
                raise ErroLegenda(f"bloco sem linha de tempo: {bloco[:40]!r}")
        ini_txt, _, fim_txt = linhas[0].partition("-->")
        inicio = parse_tempo(ini_txt)
        # ignora coordenadas X1:/Y1: que alguns editores põem após o fim
        fim = parse_tempo(fim_txt.strip().split()[0])
        if fim <= inicio:
            raise ErroLegenda(
                f"fala termina antes de começar: {linhas[0].strip()!r}")
        corpo = "\n".join(linhas[1:]).strip()
        if not corpo:
            raise ErroLegenda(f"fala sem texto em {fmt_tempo(inicio)}")
        falante, fala = _separar_falante(corpo)
        falas.append({
            "indice": len(falas) + 1,
            "inicio": round(inicio, 3),
            "fim": round(fim, 3),
            "falante": falante or "Sem nome",
            "texto": fala,
        })
    if not falas:
        raise ErroLegenda("nenhuma fala encontrada no SRT")
    return falas


def gerar_srt(falas, com_falante=True, reflow=True):
    blocos = []
    for i, f in enumerate(falas, 1):
        texto = quebrar_linhas(f["texto"]) if reflow else f["texto"]
        if com_falante and f.get("falante") and f["falante"] != "Sem nome":
            texto = f"{f['falante'].upper()}: {texto}"
        blocos.append(f"{i}\n{fmt_tempo(f['inicio'])} --> "
                      f"{fmt_tempo(f['fim'])}\n{texto}")
    return "\n\n".join(blocos) + "\n"


def gerar_vtt(falas):
    """WebVTT com classe de voz por falante: <v Mara>fala</v>."""
    blocos = ["WEBVTT"]
    for f in falas:
        voz = html.escape(f["falante"], quote=False)
        texto = html.escape(quebrar_linhas(f["texto"]), quote=False)
        blocos.append(f"{fmt_tempo(f['inicio'], '.')} --> "
                      f"{fmt_tempo(f['fim'], '.')}\n<v {voz}>{texto}</v>")
    return "\n\n".join(blocos) + "\n"


def _cor_ass(hex_cor):
    r, g, b = hex_cor[1:3], hex_cor[3:5], hex_cor[5:7]
    return f"&H00{b}{g}{r}".upper()


def gerar_ass(falas):
    """ASS com um estilo nomeado por falante (cor/fonte da paleta)."""
    estilos = estilos_por_falante(falas)
    linhas = [
        "[Script Info]", "Title: Legendas Criativas (ARA 846)",
        "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, BackColour, "
        "Bold, Alignment, MarginV",
    ]
    for nome, e in estilos.items():
        fonte = e["fonte"].split(",")[0]
        alinhamento = 8 if e["posicao"] == "cima" else 2
        linhas.append(
            f"Style: {nome},{fonte},28,{_cor_ass(e['cor'])},"
            f"{_cor_ass(e['fundo'])},-1,{alinhamento},36")
    linhas += ["", "[Events]",
               "Format: Layer, Start, End, Style, Name, Text"]
    for f in falas:
        texto = quebrar_linhas(f["texto"]).replace("\n", "\\N")
        linhas.append(
            f"Dialogue: 0,{fmt_tempo(f['inicio'], '.')[:-1]},"
            f"{fmt_tempo(f['fim'], '.')[:-1]},{f['falante']},"
            f"{f['falante']},{texto}")
    return "\n".join(linhas) + "\n"


# -------------------------------------------------------------- legibilidade
def quebrar_linhas(texto, maximo=MAX_LINHA):
    """Reparte a fala em linhas de até `maximo` caracteres."""
    limpo = " ".join(texto.split())
    if not limpo:
        return ""
    return "\n".join(textwrap.wrap(limpo, width=maximo,
                                   break_long_words=False,
                                   break_on_hyphens=False))


def _veredito(cps):
    if cps <= CPS_CONFORTAVEL:
        return "confortável"
    if cps <= CPS_LIMITE:
        return "atenção"
    return "rápido demais"


def analisar(falas):
    """Timing e legibilidade fala a fala, com sugestão acionável."""
    if not falas:
        raise ErroLegenda("nenhuma fala para analisar")
    ordenadas = sorted(falas, key=lambda f: f["inicio"])
    itens = []
    for i, f in enumerate(ordenadas):
        duracao = round(f["fim"] - f["inicio"], 3)
        caracteres = len(" ".join(f["texto"].split()))
        cps = round(caracteres / duracao, 1) if duracao else 0.0
        linhas = quebrar_linhas(f["texto"]).split("\n") if f["texto"] else []
        avisos = []
        if cps > CPS_LIMITE:
            avisos.append(
                f"{cps} CPS: estenda para "
                f"{caracteres / CPS_CONFORTAVEL:.1f}s ou encurte a fala")
        elif cps > CPS_CONFORTAVEL:
            avisos.append(f"{cps} CPS: no limite; público infantil sofre")
        if duracao < DUR_MINIMA:
            avisos.append(f"só {duracao}s em tela (mínimo {DUR_MINIMA}s)")
        if duracao > DUR_MAXIMA:
            avisos.append(f"{duracao}s em tela: divida em duas falas")
        if len(linhas) > MAX_LINHAS:
            avisos.append(f"{len(linhas)} linhas após a quebra "
                          f"(ideal até {MAX_LINHAS})")
        if i + 1 < len(ordenadas):
            folga = round(ordenadas[i + 1]["inicio"] - f["fim"], 3)
            if folga < 0:
                avisos.append(f"sobrepõe a próxima fala em {-folga}s")
        else:
            folga = None
        itens.append({
            "indice": f["indice"], "falante": f["falante"],
            "inicio": f["inicio"], "fim": f["fim"], "duracao": duracao,
            "texto": f["texto"], "caracteres": caracteres, "cps": cps,
            "veredito": _veredito(cps), "linhas": linhas,
            "duracao_ideal": round(max(DUR_MINIMA,
                                       caracteres / CPS_CONFORTAVEL), 2),
            "folga_ate_proxima": folga, "avisos": avisos,
        })
    cps_todos = [i["cps"] for i in itens]
    return {
        "falas": itens,
        "resumo": {
            "total_falas": len(itens),
            "falantes": sorted({i["falante"] for i in itens}),
            "duracao_total": round(max(i["fim"] for i in itens)
                                   - min(i["inicio"] for i in itens), 3),
            "cps_medio": round(sum(cps_todos) / len(cps_todos), 1),
            "cps_maximo": max(cps_todos),
            "confortaveis": sum(1 for i in itens
                                if i["veredito"] == "confortável"),
            "atencao": sum(1 for i in itens if i["veredito"] == "atenção"),
            "rapidas_demais": sum(1 for i in itens
                                  if i["veredito"] == "rápido demais"),
            "com_avisos": sum(1 for i in itens if i["avisos"]),
        },
    }


# --------------------------------------------------------- estilo por falante
def estilos_por_falante(falas):
    """Cada falante (na ordem em que aparece) ganha cor, balão e fonte."""
    estilos = {}
    for f in falas:
        nome = f["falante"]
        if nome in estilos:
            continue
        n = len(estilos)
        cor, fundo, forma = PALETA[n % len(PALETA)]
        # narrador/sem nome vira caixa de narração, como nos quadrinhos
        if nome.lower().startswith(("narrad", "sem nome")):
            forma, cor, fundo = "narracao", "#141414", "#ffe45e"
        estilos[nome] = {
            "cor": cor, "fundo": fundo, "forma": forma,
            "fonte": FONTES[n % len(FONTES)],
            "posicao": "cima" if forma == "narracao"
                       else POSICOES[n % len(POSICOES)],
            "negrito": forma == "grito",
            "italico": forma in ("pensamento", "sussurro"),
        }
    return estilos


# ------------------------------------------------------------------ prévia
def _balao_svg(x, y, larg, alt, estilo):
    forma, fundo, cor = estilo["forma"], estilo["fundo"], estilo["cor"]
    if forma == "grito":
        pontos = []
        cx, cy = x + larg / 2, y + alt / 2
        for k in range(24):
            ang = k * 3.14159265 / 12
            raio_x = larg / 2 if k % 2 == 0 else larg / 2 * 0.82
            raio_y = alt / 2 if k % 2 == 0 else alt / 2 * 0.78
            import math
            pontos.append(f"{cx + raio_x * math.cos(ang):.1f},"
                          f"{cy + raio_y * math.sin(ang):.1f}")
        return (f'<polygon points="{" ".join(pontos)}" fill="{fundo}" '
                f'stroke="{cor}" stroke-width="3"/>')
    if forma == "pensamento":
        bolhas = "".join(
            f'<circle cx="{x + larg * fx:.0f}" cy="{y + alt * fy:.0f}" '
            f'r="{r}" fill="{fundo}" stroke="{cor}" stroke-width="2.5"/>'
            for fx, fy, r in [(0.12, 0.25, 26), (0.5, 0.08, 34),
                              (0.88, 0.25, 26), (0.12, 0.78, 24),
                              (0.88, 0.78, 24), (0.5, 0.95, 30)])
        return (f'<rect x="{x}" y="{y}" width="{larg}" height="{alt}" '
                f'rx="34" fill="{fundo}" stroke="{cor}" stroke-width="3"/>'
                + bolhas)
    rx = 6 if forma in ("narracao", "retangular") else alt // 2
    tracejado = ' stroke-dasharray="7 5"' if forma == "sussurro" else ""
    return (f'<rect x="{x}" y="{y}" width="{larg}" height="{alt}" rx="{rx}" '
            f'fill="{fundo}" stroke="{cor}" stroke-width="3"{tracejado}/>')


def previa_svg(falas, colunas=2):
    """Página de quadrinhos: um quadro por fala, balão no estilo do falante."""
    if not falas:
        raise ErroLegenda("nenhuma fala para a prévia")
    estilos = estilos_por_falante(falas)
    analise = {i["indice"]: i for i in analisar(falas)["falas"]}
    larg_q, alt_q, margem = 380, 210, 18
    linhas_q = (len(falas) + colunas - 1) // colunas
    largura = margem * 2 + colunas * larg_q + (colunas - 1) * 14
    altura = 74 + linhas_q * alt_q + (linhas_q - 1) * 14 + margem
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#f7efdc"/>',
        f'<text x="{margem}" y="44" font-family="Georgia, serif" '
        f'font-size="30" font-weight="bold" fill="#141414">'
        f'LEGENDAS CRIATIVAS</text>',
        f'<text x="{margem}" y="64" font-family="Verdana, sans-serif" '
        f'font-size="12" fill="#555">prévia em quadrinhos · ARA 846</text>',
    ]
    fundos = ["#cfe8f5", "#fde8d7", "#e4f0d8", "#f9e2ec", "#e8e4f7", "#fff3bf"]
    for pos, f in enumerate(falas):
        col, lin = pos % colunas, pos // colunas
        x = margem + col * (larg_q + 14)
        y = 74 + lin * (alt_q + 14)
        e = estilos[f["falante"]]
        item = analise[f["indice"]]
        partes.append(
            f'<rect x="{x}" y="{y}" width="{larg_q}" height="{alt_q}" '
            f'fill="{fundos[pos % len(fundos)]}" stroke="#141414" '
            f'stroke-width="4"/>')
        # chão do quadro + personagem simples (círculo e ombros)
        cx = x + (70 if col == 0 else larg_q - 70)
        partes.append(
            f'<line x1="{x}" y1="{y + alt_q - 34}" x2="{x + larg_q}" '
            f'y2="{y + alt_q - 34}" stroke="#141414" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{y + alt_q - 78}" r="24" fill="#fff" '
            f'stroke="#141414" stroke-width="3"/>'
            f'<path d="M {cx - 34} {y + alt_q - 34} Q {cx} '
            f'{y + alt_q - 66} {cx + 34} {y + alt_q - 34}" fill="{e["cor"]}"/>')
        linhas_txt = quebrar_linhas(f["texto"], 30).split("\n")[:4]
        larg_b = min(larg_q - 36, max(150, max(len(t) for t in linhas_txt)
                                      * 9 + 44))
        alt_b = 44 + len(linhas_txt) * 19
        bx = x + (larg_q - larg_b) // 2
        by = y + 16
        partes.append(_balao_svg(bx, by, larg_b, alt_b, e))
        # rabicho apontando para o personagem
        partes.append(
            f'<polygon points="{bx + larg_b // 2 - 9},{by + alt_b - 4} '
            f'{bx + larg_b // 2 + 11},{by + alt_b - 4} {cx},{y + alt_q - 104}" '
            f'fill="{e["fundo"]}" stroke="{e["cor"]}" stroke-width="2.5"/>')
        peso = "bold" if e["negrito"] else "normal"
        estilo_fonte = "italic" if e["italico"] else "normal"
        for j, t in enumerate(linhas_txt):
            partes.append(
                f'<text x="{bx + larg_b // 2}" y="{by + 34 + j * 19}" '
                f'text-anchor="middle" font-family="{e["fonte"]}" '
                f'font-size="15" font-weight="{peso}" '
                f'font-style="{estilo_fonte}" fill="{e["cor"]}">'
                f'{html.escape(t)}</text>')
        partes.append(
            f'<rect x="{x + 8}" y="{y + alt_q - 28}" width="196" height="20" '
            f'fill="#141414"/>'
            f'<text x="{x + 14}" y="{y + alt_q - 14}" '
            f'font-family="Verdana, sans-serif" font-size="11" fill="#ffe45e">'
            f'{html.escape(f["falante"].upper())} · {item["cps"]} CPS · '
            f'{item["veredito"]}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def grafico_svg():
    """Gráfico determinístico: CPS de cada fala da demo vs. limites."""
    dados = analisar(parse_srt(SRT_DEMO))["falas"]
    largura, altura = 820, 420
    base, topo, esquerda = 340, 70, 70
    teto = 30.0
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#f7efdc"/>',
        '<text x="70" y="40" font-family="Georgia, serif" font-size="24" '
        'font-weight="bold" fill="#141414">Legibilidade da demo — CPS '
        'por fala</text>',
        '<text x="70" y="60" font-family="Verdana, sans-serif" '
        'font-size="12" fill="#555">caracteres por segundo · confortável '
        'até 17 · limite 21</text>',
    ]
    for limite, cor, rotulo in [(CPS_CONFORTAVEL, "#1e7d46", "17 confortável"),
                                (CPS_LIMITE, "#c0392b", "21 limite")]:
        y = base - (base - topo) * limite / teto
        partes.append(
            f'<line x1="{esquerda}" y1="{y:.1f}" x2="{largura - 30}" '
            f'y2="{y:.1f}" stroke="{cor}" stroke-width="2" '
            f'stroke-dasharray="8 5"/>'
            f'<text x="{largura - 26}" y="{y + 4:.1f}" text-anchor="end" '
            f'font-family="Verdana, sans-serif" font-size="11" '
            f'fill="{cor}">{rotulo}</text>')
    passo = (largura - esquerda - 50) / len(dados)
    cores = {"confortável": "#2e9e6b", "atenção": "#e8a13a",
             "rápido demais": "#d64541"}
    for i, item in enumerate(dados):
        h = (base - topo) * min(item["cps"], teto) / teto
        x = esquerda + i * passo + 10
        w = passo - 20
        partes.append(
            f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{w:.1f}" '
            f'height="{h:.1f}" fill="{cores[item["veredito"]]}" '
            f'stroke="#141414" stroke-width="2.5"/>'
            f'<text x="{x + w / 2:.1f}" y="{base - h - 8:.1f}" '
            f'text-anchor="middle" font-family="Verdana, sans-serif" '
            f'font-size="13" font-weight="bold" fill="#141414">'
            f'{item["cps"]}</text>'
            f'<text x="{x + w / 2:.1f}" y="{base + 20}" text-anchor="middle" '
            f'font-family="Verdana, sans-serif" font-size="11" '
            f'fill="#141414">#{item["indice"]} '
            f'{html.escape(item["falante"])}</text>')
    partes.append(
        f'<line x1="{esquerda}" y1="{base}" x2="{largura - 30}" y2="{base}" '
        f'stroke="#141414" stroke-width="3"/></svg>')
    return "\n".join(partes) + "\n"


# -------------------------------------------------------------------- demo
SRT_DEMO = """1
00:00:01,000 --> 00:00:04,200
NARRADORA: Naquela manhã, a cidade acordou sem legendas.

2
00:00:04,600 --> 00:00:07,400
MARA: Otto, você ouviu isso? O silêncio fez barulho.

3
00:00:07,800 --> 00:00:09,300
OTTO: Ouvi. E li também.

4
00:00:09,700 --> 00:00:11,700
MARA: Então corre! O trem das falas já vai partir sem a gente!

5
00:00:12,100 --> 00:00:15,500
OTTO: Calma. Fala curta, tempo justo: é assim que se lê.

6
00:00:15,900 --> 00:00:19,500
NARRADORA: E, balão a balão, a história voltou a caber na tela.
"""


def demo():
    falas = parse_srt(SRT_DEMO)
    analise = analisar(falas)
    return {
        "cena": "A cidade sem legendas (demo fictícia, 2026-12-16)",
        "srt": SRT_DEMO,
        "estilos": estilos_por_falante(falas),
        "analise": analise,
        "previa_svg": previa_svg(falas),
    }
