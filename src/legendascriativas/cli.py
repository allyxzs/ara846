import argparse
import json
import os
import sys

from . import __version__, core
from .server import servir


def _imprimir_analise(analise, estilos):
    r = analise["resumo"]
    print(f"{r['total_falas']} falas · {len(r['falantes'])} falantes "
          f"({', '.join(r['falantes'])}) · {r['duracao_total']}s de cena")
    print(f"CPS médio {r['cps_medio']} · máximo {r['cps_maximo']} · "
          f"confortáveis {r['confortaveis']} · atenção {r['atencao']} · "
          f"rápidas demais {r['rapidas_demais']}")
    for nome, e in estilos.items():
        print(f"  estilo {nome}: balão {e['forma']}, {e['cor']} sobre "
              f"{e['fundo']}, {e['fonte'].split(',')[0]}, {e['posicao']}")
    for f in analise["falas"]:
        print(f"  #{f['indice']} {f['falante']} "
              f"{core.fmt_tempo(f['inicio'])}–{core.fmt_tempo(f['fim'])} "
              f"({f['duracao']}s, {f['caracteres']} caracteres, "
              f"{f['cps']} CPS, {f['veredito']})")
        for aviso in f["avisos"]:
            print(f"      ! {aviso}")


def _ler(caminho):
    with open(caminho, encoding="utf-8-sig") as f:
        return f.read()


def _escrever(caminho, conteudo):
    pasta = os.path.dirname(os.path.abspath(caminho))
    os.makedirs(pasta, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara846",
        description="ARA 846 Legendas Criativas — legendas como arte: "
                    "estilo por falante, CPS e prévia em quadrinhos, "
                    "100% local.")
    p.add_argument("--version", action="version",
                   version=f"ARA 846 Legendas Criativas {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG de CPS da demo")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="página de quadrinhos em 127.0.0.1:8460")
    s.add_argument("--porta", type=int, default=core.PORTA)
    an = sub.add_parser("analisar", help="analisa um SRT (timing e CPS)")
    an.add_argument("srt")
    an.add_argument("--json", action="store_true")
    pv = sub.add_parser("previa", help="prévia SVG em quadrinhos de um SRT")
    pv.add_argument("srt")
    pv.add_argument("saida", nargs="?", default="previa.svg")
    cv = sub.add_parser("converter",
                        help="converte SRT para .vtt, .ass ou .srt reflow")
    cv.add_argument("entrada")
    cv.add_argument("saida")
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            d = core.demo()
            print(f"ARA 846 · Legendas Criativas — demo: {d['cena']}")
            _imprimir_analise(d["analise"], d["estilos"])
        elif args.comando == "grafico":
            _escrever(args.arquivo, core.grafico_svg())
            print(f"gráfico escrito em {args.arquivo}")
        elif args.comando == "serve":
            servir(args.porta)
        elif args.comando == "analisar":
            falas = core.parse_srt(_ler(args.srt))
            analise, estilos = core.analisar(falas), \
                core.estilos_por_falante(falas)
            if args.json:
                print(json.dumps({"estilos": estilos, "analise": analise},
                                 ensure_ascii=False, indent=2))
            else:
                print(f"{args.srt}:")
                _imprimir_analise(analise, estilos)
        elif args.comando == "previa":
            falas = core.parse_srt(_ler(args.srt))
            _escrever(args.saida, core.previa_svg(falas))
            print(f"prévia em quadrinhos ({len(falas)} quadros) → {args.saida}")
        elif args.comando == "converter":
            falas = core.parse_srt(_ler(args.entrada))
            ext = os.path.splitext(args.saida)[1].lower()
            if ext == ".vtt":
                conteudo = core.gerar_vtt(falas)
            elif ext == ".ass":
                conteudo = core.gerar_ass(falas)
            elif ext == ".srt":
                conteudo = core.gerar_srt(falas)
            else:
                raise core.ErroLegenda(
                    "saída deve terminar em .vtt, .ass ou .srt")
            _escrever(args.saida, conteudo)
            print(f"{len(falas)} falas convertidas → {args.saida}")
    except (core.ErroLegenda, OSError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
