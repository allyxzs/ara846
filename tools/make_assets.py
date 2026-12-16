#!/usr/bin/env python3
"""Gera assets/logo.svg, assets/print.png e assets/demo.gif (PIL).

O print imita a página de quadrinhos da UI; o GIF mostra os balões
aparecendo quadro a quadro, com o carimbo de CPS de cada fala.
"""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")

PAPEL = (247, 239, 220)
TINTA = (20, 20, 20)
AMARELO = (255, 228, 94)
VERMELHO = (192, 57, 43)
FUNDOS = [(207, 232, 245), (253, 232, 215), (228, 240, 216),
          (249, 226, 236), (232, 228, 247), (255, 243, 191)]

QUADROS = [
    ("NARRADORA", "Naquela manhã, a cidade acordou sem legendas.",
     "narracao", (255, 228, 94), TINTA, "14,1 CPS · confortável"),
    ("MARA", "Otto, você ouviu isso? O silêncio fez barulho.",
     "retangular", (255, 233, 201), (140, 29, 24), "16,4 CPS · confortável"),
    ("OTTO", "Ouvi. E li também.",
     "pensamento", (217, 242, 240), (11, 85, 99), "12,0 CPS · confortável"),
    ("MARA", "Então corre! O trem das falas já vai partir sem a gente!",
     "retangular", (255, 233, 201), (140, 29, 24), "28,0 CPS · rápido demais!"),
    ("OTTO", "Calma. Fala curta, tempo justo: é assim que se lê.",
     "pensamento", (217, 242, 240), (11, 85, 99), "14,7 CPS · confortável"),
    ("NARRADORA", "E, balão a balão, a história voltou a caber na tela.",
     "narracao", (255, 228, 94), TINTA, "14,4 CPS · confortável"),
]


def fonte(tamanho, negrito=False, serifada=False):
    candidatos = []
    if serifada:
        candidatos = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                      "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"]
    elif negrito:
        candidatos = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                      "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    else:
        candidatos = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                      "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    for caminho in candidatos:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def logo_svg():
    return """<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
  <rect width="240" height="240" rx="28" fill="#f7efdc"/>
  <rect x="14" y="14" width="212" height="212" fill="none" stroke="#141414" stroke-width="6"/>
  <ellipse cx="120" cy="96" rx="86" ry="58" fill="#ffffff" stroke="#141414" stroke-width="6"/>
  <polygon points="96,146 128,146 84,196" fill="#ffffff" stroke="#141414" stroke-width="6" stroke-linejoin="round"/>
  <line x1="62" y1="80" x2="178" y2="80" stroke="#c0392b" stroke-width="9" stroke-linecap="round"/>
  <line x1="78" y1="106" x2="162" y2="106" stroke="#141414" stroke-width="9" stroke-linecap="round"/>
  <circle cx="196" cy="42" r="30" fill="#ffe45e" stroke="#141414" stroke-width="5"/>
  <text x="196" y="52" text-anchor="middle" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#141414">846</text>
</svg>
"""


def _quadro(d, x, y, w, h, i, mostrar_texto=True):
    nome, fala, forma, fundo_balao, cor, carimbo = QUADROS[i]
    d.rectangle([x, y, x + w, y + h], fill=FUNDOS[i % len(FUNDOS)],
                outline=TINTA, width=4)
    # personagem
    cx, cy = x + 52, y + h - 62
    d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=(255, 255, 255),
              outline=TINTA, width=3)
    d.ellipse([cx - 11, cy - 6, cx - 5, cy], fill=TINTA)
    d.ellipse([cx + 5, cy - 6, cx + 11, cy], fill=TINTA)
    d.arc([cx - 10, cy + 2, cx + 10, cy + 16], 15, 165, fill=TINTA, width=3)
    d.pieslice([cx - 36, cy + 18, cx + 36, cy + 78], 180, 360, fill=cor)
    if mostrar_texto:
        linhas = textwrap.wrap(fala, 26)
        bw, bh = w - 70, 34 + len(linhas) * 21
        bx, by = x + (w - bw) // 2 + 14, y + 14
        if forma == "oval":
            d.ellipse([bx, by, bx + bw, by + bh], fill=fundo_balao,
                      outline=cor, width=3)
            d.polygon([(bx + bw // 2 - 10, by + bh - 6),
                       (bx + bw // 2 + 12, by + bh - 6), (cx + 16, cy - 26)],
                      fill=fundo_balao, outline=cor)
        elif forma == "pensamento":
            d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=34,
                                fill=fundo_balao, outline=cor, width=3)
            for fx, fy, r in [(0.03, 0.18, 13), (0.97, 0.18, 13),
                              (0.03, 0.85, 11), (0.97, 0.85, 11)]:
                ccx, ccy = bx + bw * fx, by + bh * fy
                d.ellipse([ccx - r, ccy - r, ccx + r, ccy + r],
                          fill=fundo_balao, outline=cor, width=3)
            d.ellipse([cx + 26, cy - 34, cx + 42, cy - 18],
                      fill=fundo_balao, outline=cor, width=3)
        else:
            d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8,
                                fill=fundo_balao, outline=cor, width=3)
            if forma != "narracao":
                d.polygon([(bx + bw // 2 - 10, by + bh - 2),
                           (bx + bw // 2 + 12, by + bh - 2), (cx + 16, cy - 26)],
                          fill=fundo_balao, outline=cor)
        for j, linha in enumerate(linhas):
            d.text((bx + bw // 2, by + 18 + j * 21), linha, font=fonte(15),
                   fill=cor, anchor="mm")
        cor_carimbo = VERMELHO if "rápido" in carimbo else (30, 125, 70)
        tw = d.textlength(carimbo, font=fonte(12, negrito=True))
        d.rectangle([x + w - tw - 22, y + h - 58, x + w - 10, y + h - 34],
                    fill=(255, 255, 255), outline=cor_carimbo, width=3)
        d.text((x + w - 16, y + h - 46), carimbo,
               font=fonte(12, negrito=True), fill=cor_carimbo, anchor="rm")
    d.rectangle([x, y + h - 26, x + w, y + h], fill=TINTA)
    d.text((x + 10, y + h - 13), nome, font=fonte(13, negrito=True),
           fill=AMARELO, anchor="lm")


def pagina(revelados=6, largura=1060, altura=820):
    img = Image.new("RGB", (largura, altura), (232, 220, 192))
    d = ImageDraw.Draw(img)
    for gx in range(7, largura, 14):
        for gy in range(7, altura, 14):
            d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(201, 185, 141))
    d.rectangle([26, 22, largura - 14, altura - 10], fill=TINTA)
    d.rectangle([14, 10, largura - 26, altura - 22], fill=PAPEL,
                outline=TINTA, width=5)
    d.text(((largura - 12) // 2, 58), "LEGENDAS CRIATIVAS",
           font=fonte(46, serifada=True), fill=TINTA, anchor="mm")
    d.text(((largura - 12) // 2, 96),
           "LEGENDAS COMO ARTE · BALÃO POR FALANTE · LEITURA NO TEMPO CERTO",
           font=fonte(14, negrito=True), fill=VERMELHO, anchor="mm")
    d.line([40, 118, largura - 52, 118], fill=TINTA, width=5)
    d.ellipse([largura - 150, 24, largura - 64, 110], fill=AMARELO,
              outline=TINTA, width=3)
    d.text((largura - 107, 58), "100%", font=fonte(17, negrito=True),
           fill=TINTA, anchor="mm")
    d.text((largura - 107, 80), "LOCAL", font=fonte(14, negrito=True),
           fill=TINTA, anchor="mm")
    qw, qh, gap, x0, y0 = 480, 200, 18, 40, 140
    for i in range(6):
        x = x0 + (i % 2) * (qw + gap)
        y = y0 + (i // 2) * (qh + gap)
        _quadro(d, x, y, qw, qh, i, mostrar_texto=(i < revelados))
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(logo_svg())
    pagina().save(os.path.join(ASSETS, "print.png"))
    quadros = [pagina(revelados=n) for n in range(0, 7)]
    quadros += [quadros[-1]] * 3
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=650, loop=0)
    print("assets gerados: logo.svg, print.png, demo.gif")


if __name__ == "__main__":
    main()
