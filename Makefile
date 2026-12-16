.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara846 demo

grafico:
	./bin/ara846 grafico assets/grafico.svg

serve:
	./bin/ara846 serve

assets:
	python3 tools/make_assets.py
	./bin/ara846 grafico assets/grafico.svg

check: test
	./bin/ara846 demo
	./bin/ara846 analisar exemplo/legendas.srt
	./bin/ara846 grafico /tmp/grafico-846.svg
	diff assets/grafico.svg /tmp/grafico-846.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
