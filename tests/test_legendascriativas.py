import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from legendascriativas import core  # noqa: E402
from legendascriativas.cli import main  # noqa: E402
from legendascriativas.server import fazer_handler  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")


class TestTempo(unittest.TestCase):
    def test_parse_e_formata(self):
        self.assertEqual(core.parse_tempo("01:02:03,250"), 3723.25)
        self.assertEqual(core.fmt_tempo(3723.25), "01:02:03,250")
        self.assertEqual(core.fmt_tempo(61.5, "."), "00:01:01.500")

    def test_tempo_invalido(self):
        for ruim in ("1:2:3", "00:99:00,000", "abc"):
            with self.assertRaises(core.ErroLegenda):
                core.parse_tempo(ruim)


class TestSrt(unittest.TestCase):
    def test_parse_demo_com_falantes(self):
        falas = core.parse_srt(core.SRT_DEMO)
        self.assertEqual(len(falas), 6)
        self.assertEqual([f["falante"] for f in falas],
                         ["Narradora", "Mara", "Otto", "Mara", "Otto",
                          "Narradora"])
        self.assertNotIn("MARA:", falas[1]["texto"])

    def test_falante_com_colchetes_e_sem_nome(self):
        falas = core.parse_srt(
            "1\n00:00:00,000 --> 00:00:02,000\n[Lia] Oi!\n\n"
            "2\n00:00:02,500 --> 00:00:04,000\nSó uma legenda comum.\n")
        self.assertEqual(falas[0]["falante"], "Lia")
        self.assertEqual(falas[1]["falante"], "Sem nome")

    def test_erros(self):
        for ruim in ("", "sem tempo nenhum",
                     "1\n00:00:02,000 --> 00:00:01,000\nInvertida.\n",
                     "1\n00:00:00,000 --> 00:00:01,000\n"):
            with self.assertRaises(core.ErroLegenda):
                core.parse_srt(ruim)

    def test_ida_e_volta_srt(self):
        falas = core.parse_srt(core.SRT_DEMO)
        de_novo = core.parse_srt(core.gerar_srt(falas))
        self.assertEqual([(f["inicio"], f["fim"], f["falante"])
                          for f in de_novo],
                         [(f["inicio"], f["fim"], f["falante"])
                          for f in falas])

    def test_exemplo_do_repo(self):
        with open(os.path.join(RAIZ, "exemplo", "legendas.srt"),
                  encoding="utf-8") as f:
            falas = core.parse_srt(f.read())
        self.assertEqual(len(falas), 5)
        self.assertEqual(core.analisar(falas)["resumo"]["rapidas_demais"], 1)


class TestLegibilidade(unittest.TestCase):
    def test_cps_e_vereditos(self):
        analise = core.analisar(core.parse_srt(core.SRT_DEMO))
        por_indice = {f["indice"]: f for f in analise["falas"]}
        # fala 4 foi desenhada rápida demais; fala 3, confortável
        self.assertEqual(por_indice[4]["veredito"], "rápido demais")
        self.assertGreater(por_indice[4]["cps"], core.CPS_LIMITE)
        self.assertEqual(por_indice[3]["veredito"], "confortável")
        self.assertTrue(any("estenda" in a for a in por_indice[4]["avisos"]))
        r = analise["resumo"]
        self.assertEqual(r["total_falas"], 6)
        self.assertEqual(r["confortaveis"] + r["atencao"]
                         + r["rapidas_demais"], 6)

    def test_sobreposicao_e_duracao_curta(self):
        falas = core.parse_srt(
            "1\n00:00:00,000 --> 00:00:00,400\nOi.\n\n"
            "2\n00:00:00,300 --> 00:00:03,000\nAtropelei.\n")
        itens = core.analisar(falas)["falas"]
        self.assertTrue(any("sobrepõe" in a for a in itens[0]["avisos"]))
        self.assertTrue(any("em tela" in a for a in itens[0]["avisos"]))
        self.assertLess(itens[0]["folga_ate_proxima"], 0)

    def test_quebra_de_linhas(self):
        texto = " ".join(["palavra"] * 20)
        linhas = core.quebrar_linhas(texto).split("\n")
        self.assertTrue(all(len(ln) <= core.MAX_LINHA for ln in linhas))
        self.assertEqual(" ".join(linhas), texto)


class TestEstilosEConversao(unittest.TestCase):
    def test_estilo_por_falante(self):
        estilos = core.estilos_por_falante(core.parse_srt(core.SRT_DEMO))
        self.assertEqual(set(estilos), {"Narradora", "Mara", "Otto"})
        # narradora vira caixa de narração no topo, como nos quadrinhos
        self.assertEqual(estilos["Narradora"]["forma"], "narracao")
        self.assertEqual(estilos["Narradora"]["posicao"], "cima")
        self.assertNotEqual(estilos["Mara"]["cor"], estilos["Otto"]["cor"])

    def test_vtt_com_voz(self):
        vtt = core.gerar_vtt(core.parse_srt(core.SRT_DEMO))
        self.assertTrue(vtt.startswith("WEBVTT"))
        self.assertIn("<v Mara>", vtt)
        self.assertIn("00:00:04.600 --> 00:00:07.400", vtt)

    def test_ass_com_estilos(self):
        ass = core.gerar_ass(core.parse_srt(core.SRT_DEMO))
        self.assertIn("Style: Mara,", ass)
        self.assertIn("Style: Narradora,", ass)
        self.assertEqual(ass.count("Dialogue:"), 6)


class TestPreviaEGrafico(unittest.TestCase):
    def test_previa_svg(self):
        svg = core.previa_svg(core.parse_srt(core.SRT_DEMO))
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("LEGENDAS CRIATIVAS", svg)
        self.assertIn("MARA", svg)
        self.assertIn("CPS", svg)
        # determinística
        self.assertEqual(svg, core.previa_svg(core.parse_srt(core.SRT_DEMO)))

    def test_previa_escapa_html(self):
        falas = core.parse_srt(
            "1\n00:00:00,000 --> 00:00:03,000\nMARA: <script>alert(1)</script>\n")
        self.assertNotIn("<script>", core.previa_svg(falas))

    def test_grafico_deterministico_e_igual_ao_asset(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        caminho = os.path.join(RAIZ, "assets", "grafico.svg")
        if os.path.exists(caminho):
            with open(caminho, encoding="utf-8") as f:
                self.assertEqual(f.read(), svg)

    def test_demo_deterministica(self):
        d1, d2 = core.demo(), core.demo()
        self.assertEqual(d1["analise"], d2["analise"])
        self.assertEqual(d1["previa_svg"], d2["previa_svg"])


class TestCli(unittest.TestCase):
    def test_demo_e_version(self):
        self.assertEqual(main(["demo"]), 0)
        with self.assertRaises(SystemExit) as ctx:
            main(["--version"])
        self.assertEqual(ctx.exception.code, 0)

    def test_analisar_exemplo_e_erro(self):
        exemplo = os.path.join(RAIZ, "exemplo", "legendas.srt")
        self.assertEqual(main(["analisar", exemplo]), 0)
        self.assertEqual(main(["analisar", "/nao/existe.srt"]), 1)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara846", "porta": 8460})

    def test_pagina_e_demo(self):
        status, pagina = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Legendas", pagina)
        self.assertIn("balao", pagina)
        status, corpo = self._get("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual(dados["analise"]["resumo"]["total_falas"], 6)
        self.assertIn("Mara", dados["estilos"])

    def test_post_analisar(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps({"srt": core.SRT_DEMO}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            dados = json.loads(r.read())
        self.assertEqual(dados["analise"]["resumo"]["rapidas_demais"], 1)
        self.assertTrue(dados["previa_svg"].startswith("<svg"))

    def test_post_invalido_e_404(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps({"srt": "lixo"}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/nada")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
