import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara846",
                                     "porta": core.PORTA})
                elif self.path == "/api/demo":
                    self._json(200, core.demo())
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroLegenda as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            if self.path != "/api/analisar":
                return self._json(404, {"erro": "rota não encontrada"})
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 262144:
                    raise core.ErroLegenda("corpo grande demais (máx. 256 KiB)")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                srt = corpo.get("srt")
                if not isinstance(srt, str):
                    raise core.ErroLegenda('envie JSON {"srt": "..."}')
                falas = core.parse_srt(srt)
                self._json(200, {
                    "estilos": core.estilos_por_falante(falas),
                    "analise": core.analisar(falas),
                    "previa_svg": core.previa_svg(falas),
                    "vtt": core.gerar_vtt(falas),
                })
            except (ValueError, core.ErroLegenda) as e:
                self._json(400, {"erro": str(e)})

        def do_PUT(self):
            self._json(405, {"erro": "método não permitido"})

        do_DELETE = do_PUT
        do_PATCH = do_PUT

    return Handler


def servir(porta=core.PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 846 Legendas Criativas em http://127.0.0.1:{porta} "
          "(Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
